"""Portable UDP worker, retaining computed answers until shutdown."""
import argparse
import json
import socket
import time
from pathlib import Path
from protocol import Wire, JOIN, HEARTBEAT, TASK, RESULT, ACK, STOP
from compute import calculate

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--server', default='127.0.0.1')
    ap.add_argument('--port', type=int, default=39061)
    ap.add_argument('--id', type=int, required=True)
    ap.add_argument('--run-id', type=int, default=361001)
    ap.add_argument('--out', default='results/manual')
    args = ap.parse_args()
    if not 1 <= args.id <= 0xffffffff:
        ap.error('worker id must be a nonzero uint32')
    address = (socket.gethostbyname(args.server), args.port)
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(('0.0.0.0', 0)); sock.settimeout(0.02)
        wire = Wire(sock, Path(args.out)/f'worker_{args.id}.jsonl')
        cache, unacked = {}, {}
        last_join = last_beat = 0.0
        started = time.monotonic(); deadline = started + 95
        compute_seconds = executions = cache_hits = 0
        def send(kind, task=0, attempt=0, payload=b''):
            wire.send(address, kind=kind, run=args.run_id, worker=args.id,
                      task=task, attempt=attempt, payload=payload)
        while time.monotonic() < deadline:
            now = time.monotonic()
            if now-last_join >= 1:
                send(JOIN); last_join = now
            if now-last_beat >= 0.5:
                send(HEARTBEAT); last_beat = now
            for key, entry in list(unacked.items()):
                if now-entry['sent'] >= 0.3:
                    send(RESULT, *key, entry['payload']); entry['sent'] = now
            try:
                p, source = wire.receive()
                if source != address or p['run'] != args.run_id or p['worker'] != args.id:
                    continue
                if p['kind'] == STOP:
                    break
                if p['kind'] == TASK:
                    tid = p['task']; key = (tid, p['attempt'])
                    if tid not in cache:
                        begin = time.monotonic(); cache[tid] = (p['payload'], calculate(p['payload']))
                        compute_seconds += time.monotonic()-begin; executions += 1
                    elif cache[tid][0] != p['payload']:
                        continue
                    else:
                        cache_hits += 1
                    answer = cache[tid][1]
                    send(RESULT, *key, answer)
                    unacked[key] = dict(payload=answer, sent=time.monotonic())
                elif p['kind'] == ACK:
                    unacked.pop((p['task'], p['attempt']), None)
            except (socket.timeout, ValueError):
                pass
        elapsed = time.monotonic()-started
        Path(args.out, f'worker_{args.id}_summary.json').write_text(json.dumps(dict(
            worker_id=args.id, executions=executions, cache_hits=cache_hits,
            compute_time_ms=compute_seconds*1000,
            worker_idle_time_ms=(elapsed-compute_seconds)*1000,
            unacknowledged_results=len(unacked)), indent=2))
        wire.log.close()
        print(f'Worker {args.id}: {executions} computations, {cache_hits} cached replies', flush=True)
        if unacked:
            raise SystemExit('Stopped with unacknowledged results')

if __name__ == '__main__':
    main()
