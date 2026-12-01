"""Single-threaded UDP dispatcher; one outstanding task per worker."""
import argparse
import collections
import json
import socket
import time
from pathlib import Path
from protocol import Wire, JOIN, HEARTBEAT, TASK, RESULT, ACK, WELCOME, STOP
from compute import TASK_BODY, calculate

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--host', default='127.0.0.1')
    ap.add_argument('--port', type=int, default=39061)
    ap.add_argument('--tasks', type=int, default=1000)
    ap.add_argument('--workers', type=int, default=4)
    ap.add_argument('--run-id', type=int, default=361001)
    ap.add_argument('--timeout', type=float, default=1.0)
    ap.add_argument('--out', default='results/manual')
    args = ap.parse_args()
    if min(args.tasks, args.workers, args.timeout) <= 0:
        ap.error('tasks, workers and timeout must be positive')
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind((args.host, args.port)); sock.settimeout(0.02)
        wire = Wire(sock, out / 'server.jsonl')
        workers, active, done = {}, {}, {}
        pending = collections.deque(range(1, args.tasks + 1))
        attempts = collections.Counter()
        duplicates = reassignments = 0
        start = None; finish = None; deadline = time.monotonic() + 90
        (out / 'ready.tmp').write_text(str(sock.getsockname()[1]))
        (out / 'ready.tmp').replace(out / 'ready')
        print('Dispatcher ready', sock.getsockname(), flush=True)
        def send(wid, kind, task=0, attempt=0, payload=b''):
            wire.send(workers[wid]['address'], kind=kind, run=args.run_id,
                      worker=wid, task=task, attempt=attempt, payload=payload)
        while time.monotonic() < deadline:
            now = time.monotonic()
            try:
                p, address = wire.receive()
                wid = p['worker']
                if p['run'] != args.run_id or wid == 0:
                    continue
                if p['kind'] == JOIN:
                    if wid not in workers or workers[wid]['address'] == address:
                        workers[wid] = dict(address=address, seen=now)
                        send(wid, WELCOME)
                elif wid in workers and workers[wid]['address'] == address:
                    workers[wid]['seen'] = now
                    if p['kind'] == RESULT:
                        tid = p['task']
                        if tid in done and p['payload'] == done[tid]:
                            duplicates += 1
                            send(wid, ACK, tid, p['attempt'])
                        elif (tid in active and active[tid]['worker'] == wid and
                              active[tid]['attempt'] == p['attempt'] and
                              p['payload'] == calculate(TASK_BODY.pack((tid-1)*200, 200))):
                            done[tid] = p['payload']; del active[tid]
                            send(wid, ACK, tid, p['attempt'])
            except (socket.timeout, ValueError):
                pass
            now = time.monotonic()
            if start is None and len(workers) >= args.workers:
                start = now
            if start is not None and finish is None:
                for tid, assignment in list(active.items()):
                    if now - assignment['sent'] >= args.timeout:
                        pending.appendleft(tid); del active[tid]
                busy = {a['worker'] for a in active.values()}
                for wid in sorted(workers):
                    if pending and wid not in busy and now-workers[wid]['seen'] < 2.0:
                        tid = pending.popleft(); attempts[tid] += 1
                        if attempts[tid] > 65535:
                            raise RuntimeError('attempt counter exhausted')
                        if attempts[tid] > 1:
                            reassignments += 1
                        active[tid] = dict(worker=wid, attempt=attempts[tid], sent=now)
                        send(wid, TASK, tid, attempts[tid], TASK_BODY.pack((tid-1)*200, 200))
                if len(done) == args.tasks:
                    finish = now
                    print(f'Completed {len(done)}/{args.tasks} unique tasks', flush=True)
            if finish is not None and now-finish > 1.5:
                # Repeated stop tolerates occasional shutdown datagram loss.
                for _ in range(3):
                    for wid in workers:
                        send(wid, STOP)
                break
        metrics = dict(run_id=args.run_id, tasks_completed=len(done), expected_tasks=args.tasks,
            workers_registered=len(workers), total_completion_time=(finish-start) if finish else None,
            reassigned_task_count=reassignments, duplicate_results_dropped=duplicates,
            passed=len(done)==args.tasks)
        (out/'summary.json').write_text(json.dumps(metrics, indent=2))
        (out/'results.json').write_text(json.dumps({t:v.hex() for t,v in sorted(done.items())}))
        wire.log.close()
        if not metrics['passed']:
            raise SystemExit('Incomplete run')

if __name__ == '__main__':
    main()
