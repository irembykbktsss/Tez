"""Reproduce preparation evidence only. No P4/P5 experiment is executed."""
from pathlib import Path
import argparse
import csv
import json
import math
import os
import subprocess
import sys
from verify_package import verify

PACKAGE = Path(__file__).resolve().parent
TABLES = (
    'p3_absolute_comparisons.csv',
    'p3_station_attribution.csv',
    'p3_static_neighbors.csv',
    'p3_static_neighbor_summary.csv',
    'provider_static_eligibility.csv',
    'p4_candidate_regions_metadata_only.csv',
    'p4_region_summary_metadata_only.csv',
)


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        return reader.fieldnames, list(reader)


def same_value(actual, expected):
    if actual == expected:
        return True
    try:
        a, b = float(actual), float(expected)
        return math.isfinite(a) and math.isfinite(b) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-10)
    except (ValueError, TypeError):
        return False


def compare_tables(output):
    comparisons = []
    for name in TABLES:
        columns, actual = rows(output / name)
        expected_columns, expected = rows(PACKAGE / 'evidence' / name)
        if columns != expected_columns or len(actual) != len(expected):
            raise ValueError('CSV yapisi veya satir sayisi farkli: ' + name)
        for index, (a, b) in enumerate(zip(actual, expected), start=2):
            for column in columns:
                if not same_value(a[column], b[column]):
                    raise ValueError(f'CSV farki: {name}, satir {index}, alan {column}')
        comparisons.append({'file': name, 'rows': len(actual), 'match': True})
    return comparisons


def execute(script, arguments, log):
    environment = dict(os.environ, PYTHONUTF8='1')
    with log.open('w', encoding='utf-8', newline='\n') as stream:
        result = subprocess.run(
            [sys.executable, str(PACKAGE / script), *arguments],
            stdout=stream, stderr=subprocess.PIPE,
            text=True, encoding='utf-8', env=environment)
    if result.returncode:
        raise RuntimeError(script + ': ' + result.stderr.strip())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=PACKAGE.parent,
                        help='urbanev_p1_p2 klasorunu iceren Tez dizini')
    parser.add_argument('--out', type=Path, default=PACKAGE / 'evidence_reproduced')
    args = parser.parse_args()
    repo, output = args.repo.resolve(), args.out.resolve()
    try:
        count = verify()
        print(f'Paket butunlugu: OK ({count} dosya)', flush=True)
        # Keep original scientific files and the shipped reference evidence intact.
        if output.is_relative_to(repo / 'urbanev_p1_p2') or output == PACKAGE / 'evidence':
            raise ValueError('Cikti P3 veya referans evidence klasorune yazilamaz.')
        output.mkdir(parents=True, exist_ok=True)
        print('P3 sonuc ve istasyon bilgileri inceleniyor...', flush=True)
        execute('audit_existing.py', ['--repo', str(repo), '--out', str(output)], output / 'audit_console.json')
        execute('math_checks.py', ['--out', str(output / 'math_checks.json')], output / 'math_console.json')
        comparisons = compare_tables(output)
        mathematical = json.loads((output / 'math_checks.json').read_text(encoding='utf-8'))
        reference = json.loads((PACKAGE / 'evidence' / 'math_checks.json').read_text(encoding='utf-8'))
        if mathematical != reference or not mathematical.get('all_exact_checks_pass'):
            raise ValueError('Matematik kontrolleri referansla uyusmuyor.')
        audit = json.loads((output / 'audit_summary.json').read_text(encoding='utf-8'))
        if audit.get('p4_p5_experiments_run') or not audit.get('original_scientific_files_unchanged'):
            raise ValueError('Hazirlik kapsami veya kaynak butunlugu kontrolu basarisiz.')
        summary = {
            'package_hash_check_pass': True,
            'csv_reference_comparisons': comparisons,
            'csv_numeric_tolerance': {'relative': 1e-10, 'absolute': 1e-10},
            'synthetic_math_checks': mathematical['exact_jensen_cases'],
            'math_reference_match': True,
            'source_commit': audit['audited_worktree_commit'],
            'source_file_enumeration': audit['source_file_enumeration'],
            'p3_source_files_unchanged': True,
            'p4_p5_experiments_run': False,
            'all_checks_pass': True,
        }
        (output / 'run_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print('CSV karsilastirmasi: OK (7/7)')
        print(f"Matematik kontrolleri: OK ({mathematical['exact_jensen_cases']} ornek)")
        print('P3 kaynak dosyalari degismedi.')
        print('P4/P5 deneyi calistirilmadi.')
        print('HAZIRLIK KONTROLLERI BASARILI')
        print('Ciktilar: ' + str(output))
    except (OSError, ValueError, RuntimeError) as exc:
        print('HATA: ' + str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
