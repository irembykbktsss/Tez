"""P2 mathematical primitives. No real-data outage experiment or P4 ranking."""
import numpy as np

DELTA_HOURS=5/60

def represent(values, minutes):
    """Redistribute each complete time-block's sum uniformly to 5-minute bins.

    Input last axis is a complete day (288 bins) or complete consecutive days.
    Values are interval device-hours, not busy counts. Missing values fail.
    """
    a=np.asarray(values,dtype=float)
    if minutes not in (5,60,1440):raise ValueError('Unsupported resolution')
    if not np.isfinite(a).all():raise ValueError('Missing/invalid values cannot be imputed as zero')
    if (a<0).any():raise ValueError('Negative device-hours')
    n=minutes//5
    if a.shape[-1]%288:raise ValueError('Represent complete calendar days only')
    b=a.reshape(*a.shape[:-1],-1,n).mean(axis=-1)
    return np.repeat(b,n,axis=-1)

def single_outage_loss(service, neighbor_idle, start, repair_minutes, share=1.0):
    """Loss for ONE failed station; each alternative interval capacity used once.

    service: device-hours per 5-min bin; neighbor_idle: alternatives x bins.
    Transfer is instantaneous, divisible service, with no deferral or queue.
    """
    d=np.asarray(service,dtype=float);c=np.asarray(neighbor_idle,dtype=float)
    if c.ndim!=2 or c.shape[1]!=len(d):raise ValueError('Capacity dimensions')
    if not np.isfinite(d).all() or not np.isfinite(c).all():raise ValueError('Missing values')
    if (d<0).any() or (c<0).any() or not 0<=share<=1:raise ValueError('Negative value or invalid share')
    if repair_minutes<=0 or repair_minutes%5:raise ValueError('Repair duration must be a positive 5-minute multiple')
    end=start+repair_minutes//5
    if start<0 or end>len(d):raise ValueError('Outage window outside observed support')
    residual=np.maximum(d-share*c.sum(axis=0),0)
    return float(residual[start:end].sum())

def priority_score(service, neighbor_idle, starts, weights=None, normal_minutes=120, fast_minutes=30, share=1.0):
    if not 0<fast_minutes<normal_minutes:raise ValueError('Repair duration ordering')
    if len(starts)==0:raise ValueError('No eligible training start times')
    w=np.ones(len(starts))/len(starts) if weights is None else np.asarray(weights,dtype=float)
    if len(w)!=len(starts) or not np.isfinite(w).all() or (w<0).any() or not np.isclose(w.sum(),1):raise ValueError('Invalid start probabilities')
    values=[single_outage_loss(service,neighbor_idle,s,normal_minutes,share)-single_outage_loss(service,neighbor_idle,s,fast_minutes,share) for s in starts]
    return float(np.dot(w,values))

def stable_top_k(scores, station_ids, k):
    if not 0<=k<=len(station_ids):raise ValueError('Invalid k')
    return [sid for sid,score in sorted(zip(station_ids,scores),key=lambda x:(-round(float(x[1]),10),int(x[0])))[:k]]
