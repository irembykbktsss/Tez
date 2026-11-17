"""Fetch only 30 raw UrbanEV station members using bounded ZIP range requests."""
from pathlib import Path
import csv, io, json, struct, zlib, hashlib, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT
RAW = PROJECT / 'data' / 'raw'
META = PROJECT / 'data' / 'metadata'
for d in (RAW, META, PROJECT/'outputs', PROJECT/'src', PROJECT/'tests'):
    d.mkdir(parents=True, exist_ok=True)
URL = 'https://drive.usercontent.google.com/download?id=1OEpo-XDocd33aK3MbgDt9S5bcqwiAFPQ&export=download&confirm=t'
START, END = '2022-12-10', '2023-01-07'
AUDIT_START, AUDIT_END = '2022-12-09 23:55:00', '2023-01-07 00:00:00'
LOG = []

def get_range(start, end):
    req = urllib.request.Request(URL, headers={'Range': f'bytes={start}-{end}'})
    with urllib.request.urlopen(req, timeout=40) as r:
        b = r.read(end-start+2)
        if r.status != 206 or len(b) != end-start+1:
            raise ValueError(f'Invalid range response {r.status}, bytes={len(b)}')
        cr = r.headers.get('Content-Range')
        if not cr.startswith(f'bytes {start}-{end}/'):
            raise ValueError(f'Wrong range {cr}')
        LOG.append({'start':start, 'end':end, 'status':r.status,'content_range':cr})
        return b

with urllib.request.urlopen(urllib.request.Request(URL,headers={'Range':'bytes=-65536'}),timeout=40) as response:
    tail=response.read(65537)
    if response.status!=206 or len(tail)!=65536: raise ValueError('ZIP tail range unavailable')
pos = tail.rfind(b'PK\x05\x06')
sig, disk, cd_disk, n_disk, n, cd_size, cd_offset, comment_size = struct.unpack_from('<4s4H2LH', tail, pos)
cd = get_range(cd_offset, cd_offset+cd_size-1)
entries = {}
p = 0
while p < len(cd):
    fields=struct.unpack_from('<4s6H3L5H2L', cd, p)
    if fields[0] != b'PK\x01\x02': raise ValueError('Invalid central directory')
    nl,el,cl = fields[10:13]
    name=cd[p+46:p+46+nl].decode('utf-8')
    entries[name]={'name':name,'method':fields[4],'crc32':fields[7], 'compressed_size':fields[8], 'size':fields[9], 'local_offset':fields[16]}
    p += 46+nl+el+cl
(META/'archive_index.json').write_text(json.dumps({'url':URL,'entries':list(entries.values()),'central_directory_sha256':hashlib.sha256(cd).hexdigest()},indent=2))

def fetch_member(e):
    end=e['local_offset']+30+512+e['compressed_size']-1
    b=get_range(e['local_offset'],end)
    h=struct.unpack_from('<4s5H3L2H',b)
    if h[0]!=b'PK\x03\x04': raise ValueError('Invalid local header')
    offset=30+h[-2]+h[-1]
    if offset>542: raise ValueError('Header exceeds bounded allocation')
    packed=b[offset:offset+e['compressed_size']]
    raw=zlib.decompress(packed,-15) if e['method']==8 else packed
    if len(raw)!=e['size'] or (zlib.crc32(raw)&0xffffffff)!=e['crc32']:
        raise ValueError('ZIP member integrity failure')
    return raw

prefix='UrbanEVDataset/20220901-20230228_station-raw/'
meta_files={}
for suffix in ['station_information.csv','pile_rated_power.csv']:
    key=prefix+suffix
    raw=fetch_member(entries[key]); (META/suffix).write_bytes(raw)
    meta_files[suffix]={'member':key,'sha256':hashlib.sha256(raw).hexdigest()}
stations=pd.read_csv(META/'station_information.csv')
piles=pd.read_csv(META/'pile_rated_power.csv')
piles['station_id']=pd.to_numeric(piles['station_id'],errors='coerce')
pile_id_col='pile_id' if 'pile_id' in piles else 'pileNo'
audit=[]
for row in stations.to_dict('records'):
    sid=int(row['station_id']); group=piles[piles.station_id==sid]
    reasons=[]
    if len(group)!=row['charge_count']: reasons.append('cihaz_adedi_eslesmiyor')
    if len(group)==0: reasons.append('guc_kaydi_yok')
    if not (group['pileType'].eq('AC').all() and group['power'].eq(7).all()): reasons.append('tum_cihazlar_7kW_AC_degil')
    if group[pile_id_col].isna().any() or group[pile_id_col].duplicated().any(): reasons.append('cihaz_kimligi_gecersiz')
    if row['fast_count']!=0 or row['slow_count']!=row['charge_count']: reasons.append('envanter_turu_uyusmuyor')
    if not (np.isfinite(row['longitude']) and np.isfinite(row['latitude'])): reasons.append('koordinat_yok')
    if prefix+f'charge_5min/{sid}.csv' not in entries: reasons.append('ham_seri_yok')
    audit.append({**row,'power_rows':len(group),'eligible_static':not reasons,'reason':';'.join(reasons)})
audit=pd.DataFrame(audit)
eligible=audit[audit.eligible_static].copy()
anchor=eligible.loc[eligible.station_id.idxmin()]
lat0=np.deg2rad(anchor.latitude); lon0=np.deg2rad(anchor.longitude)
lat=np.deg2rad(eligible.latitude); lon=np.deg2rad(eligible.longitude)
a=np.sin((lat-lat0)/2)**2+np.cos(lat0)*np.cos(lat)*np.sin((lon-lon0)/2)**2
eligible['distance_to_anchor_m']=6371000*2*np.arcsin(np.sqrt(a))
eligible=eligible.sort_values(['distance_to_anchor_m','station_id'])
chosen=eligible.head(30).copy()
audit['selected_pilot']=audit.station_id.isin(chosen.station_id)
audit.loc[audit.eligible_static & ~audit.selected_pilot,'reason']='mekansal_pilot_sinirinin_disinda'
audit.loc[audit.selected_pilot,'reason']='en_kucuk_kimlikli_adaya_en_yakin_30_uygun_istasyon'
audit.to_csv(PROJECT/'outputs/static_selection_audit.csv',index=False)
chosen.to_csv(META/'pilot_stations.csv',index=False)

def fetch_station(sid):
    key=prefix+f'charge_5min/{sid}.csv'; raw=fetch_member(entries[key])
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig')))
    header=next(reader); time_col=header.index('time')
    rows=[r for r in reader if r and AUDIT_START<=r[time_col]<=AUDIT_END]
    out=io.StringIO(newline=''); writer=csv.writer(out,lineterminator='\n'); writer.writerow(header);writer.writerows(rows)
    sample=out.getvalue().encode('utf-8');(RAW/f'{sid}.csv').write_bytes(sample)
    return {'station_id':sid,'archive_member':key,'full_member_sha256':hashlib.sha256(raw).hexdigest(),'subset_sha256':hashlib.sha256(sample).hexdigest(),'source_csv_bytes':len(raw),'compressed_bytes':entries[key]['compressed_size'],'subset_rows':len(rows),'subset_bytes':len(sample)}

results=[]
with ThreadPoolExecutor(max_workers=4) as pool:
    futures=[pool.submit(fetch_station,int(sid)) for sid in chosen.station_id]
    for f in as_completed(futures):
        results.append(f.result());print(f'fetched {len(results)}/30: {results[-1]["station_id"]}',flush=True)
manifest={'fetched_at_utc':datetime.now(timezone.utc).isoformat(),'dataset_doi':'10.5061/dryad.np5hqc04z','archive_url':URL,'archive_size':647305188,'license':'CC0-1.0','coordinate_system':'GCJ-02 according to author repository','timestamp_timezone':'Local clock, Asia/Shanghai assumed; no timezone conversion','audit_start':START,'audit_end_exclusive':END,'guard_range':[AUDIT_START,AUDIT_END],'train_start':START,'train_end_exclusive':'2022-12-24','test_start':'2022-12-24','test_end_exclusive':END,'sample_rule':'30 nearest statically valid raw 7 kW AC stations to minimum station_id, distance then station_id tie-break; no usage values used','anchor_station_id':int(anchor.station_id),'eligible_static_count':len(eligible),'max_anchor_distance_m':float(chosen.distance_to_anchor_m.max()),'metadata':meta_files,'members':sorted(results,key=lambda x:x['station_id']),'range_requests':LOG}
(META/'manifest.json').write_text(json.dumps(manifest,indent=2,ensure_ascii=False))
print(json.dumps({k:v for k,v in manifest.items() if k not in ['members','metadata','range_requests']},indent=2,ensure_ascii=False))
