"""Run 5 real UDP baselines, validate results and retain reproducible evidence."""
import argparse
import csv
import json
import platform
import socket
import statistics
import subprocess
import sys
import time
from pathlib import Path
from compute import TASK_BODY, calculate

ROOT = Path(__file__).resolve().parent

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--runs', type=int, default=5)
    ap.add_argument('--tasks', type=int, default=1000)
    ap.add_argument('--out', default='results/baseline')
    args = ap.parse_args()
    if min(args.runs, args.tasks) <= 0:
        ap.error('runs and tasks must be positive')
    base = Path(args.out).resolve(); base.mkdir(parents=True, exist_ok=True)
    rows = []
    for repeat in range(1, args.runs+1):
        out = base/f'run_{repeat:02d}'
        if out.exists():
            raise SystemExit(f'{out} exists; choose a new --out to preserve evidence')
        out.mkdir()
        # The dispatcher obtains an available port; ready file communicates it.
        run_id = 361000 + repeat
        processes, handles = [], []
        def launch(script, *extra):
            handle = open(out/f'{script}_{len(processes)}.txt', 'w')
            handles.append(handle)
            p = subprocess.Popen([sys.executable, str(ROOT/f'{script}.py'),
                '--out', str(out), '--run-id', str(run_id), *map(str, extra)],
                cwd=ROOT, stdout=handle, stderr=subprocess.STDOUT)
            processes.append(p); return p
        try:
            server = launch('server', '--port', 0, '--tasks', args.tasks)
            ready_deadline = time.monotonic()+10
            while not (out/'ready').exists():
                if server.poll() is not None or time.monotonic() > ready_deadline:
                    raise RuntimeError('Server did not start; inspect console log')
                time.sleep(0.02)
            port = int((out/'ready').read_text())
            for wid in range(1, 5):
                launch('worker', '--port', port, '--id', wid)
            for p in processes:
                if p.wait(timeout=100) != 0:
                    raise RuntimeError('Process failed; inspect console logs')
            row = json.loads((out/'summary.json').read_text())
            results = json.loads((out/'results.json').read_text())
            assert set(results) == {str(i) for i in range(1, args.tasks+1)}
            assert all(results[str(i)] == calculate(TASK_BODY.pack((i-1)*200, 200)).hex()
                       for i in range(1, args.tasks+1)), 'Result mismatch'
            worker_rows = [json.loads((out/f'worker_{i}_summary.json').read_text()) for i in range(1,5)]
            row['executions'] = sum(w['executions'] for w in worker_rows)
            row['worker_idle_time_ms'] = sum(w['worker_idle_time_ms'] for w in worker_rows)
            row['repeat'] = repeat
            assert row['passed'] and row['workers_registered'] == 4
            assert row['executions'] == args.tasks, 'Baseline repeated computation'
            assert row['reassigned_task_count'] == row['duplicate_results_dropped'] == 0
            rows.append(row)
            print(f"Run {repeat}: {args.tasks} verified tasks; {row['total_completion_time']:.3f}s; no duplicates")
        finally:
            for p in processes:
                if p.poll() is None:
                    p.terminate()
            for p in processes:
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    p.kill(); p.wait()
            for handle in handles:
                handle.close()
    with (base/'measurements.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    times = [r['total_completion_time'] for r in rows]
    report = dict(environment=dict(python=sys.version, platform=platform.platform()),
        runs=args.runs, tasks_per_run=args.tasks, workers=4, network='real IPv4 UDP loopback; no netem',
        workload='SHA-256 of 200 big-endian uint64 values per task; deterministic, no randomness',
        total_completion_time_seconds=dict(min=min(times), median=statistics.median(times), max=max(times)),
        all_runs_passed=True)
    (base/'environment_and_summary.json').write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
