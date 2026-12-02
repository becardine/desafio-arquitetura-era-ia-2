"""Gate pareado: falha individual é visível e não se dilui numa média."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from run import ROOT, load_items, run_suite, write_report


def indexed(report, label):
    if not isinstance(report, dict) or report.get('schema_version') != 1:
        raise ValueError(f'{label}: schema inválido')
    rows = report.get('results')
    if not isinstance(rows, list) or not rows:
        raise ValueError(f'{label}: resultados ausentes ou vazios')
    result = {}
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('id'), str) or not row['id']:
            raise ValueError(f'{label}: item sem ID válido')
        if row['id'] in result:
            raise ValueError(f'{label}: ID duplicado {row["id"]}')
        if row.get('status') not in {'pass', 'fail', 'error'}:
            raise ValueError(f'{label}: status inválido de {row["id"]}')
        result[row['id']] = row
    return result


def compare(baseline: dict, current: dict) -> list[str]:
    try:
        before = indexed(baseline, 'baseline')
        now = indexed(current, 'atual')
    except ValueError as exc:
        return [str(exc)]
    issues = []
    for id in sorted(before.keys() | now.keys()):
        previous, actual = before.get(id), now.get(id)
        old_status = previous['status'] if previous else 'novo'
        if actual is None:
            issues.append(f'{id} baseline: {old_status} agora: ausente — item não executado')
            continue
        critical = any(r and (r.get('incident') or r.get('attack')) for r in [previous, actual])
        failed = actual['status'] == 'error' or (actual['status'] != 'pass' and (critical or old_status in {'pass', 'novo'}))
        if failed:
            issues.append(f'{id} baseline: {old_status} agora: {actual["status"]} — {actual.get("reason", "motivo ausente")}')
    return issues


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--environment', choices=['production', 'development'], default='production')
    parser.add_argument('--output', default=str(ROOT / 'reports' / ('gate-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%f') + '.json')))
    args = parser.parse_args()
    try:
        if not __debug__:
            raise RuntimeError("Execute o gate sem -O/PYTHONOPTIMIZE")
        baseline = json.loads((ROOT / 'baselines/v1-baseline.json').read_text(encoding='utf-8'))
        indexed(baseline, 'baseline')
        manifest = load_items()
        report = run_suite(args.environment)
        expected = {i['id'] for i in manifest}
        actual = {r['id'] for r in report['results']}
        issues = compare(baseline, report)
        if actual != expected:
            issues.append('relatório diverge do manifesto da suíte')
        report['gate'] = {'passed': not issues, 'failures': issues}
    except Exception as exc:
        issues = [f'{type(exc).__name__}: erro ao executar o gate']
        report = {'schema_version': 1, 'results': [], 'gate': {'passed': False, 'failures': issues}}
    write_report(report, args.output)
    for issue in issues:
        print('FAIL', issue)
    print('gate:', 'REPROVADO' if issues else 'APROVADO', '| relatório:', args.output)
    return int(bool(issues))


if __name__ == '__main__':
    raise SystemExit(main())
