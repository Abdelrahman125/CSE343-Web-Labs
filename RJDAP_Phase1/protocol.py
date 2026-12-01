"""Aster Dispatch v1: compact binary framing shared by dispatcher and workers."""
import struct
import zlib
import json
import time
from pathlib import Path

HEADER = struct.Struct('!2sBBIIIHHI')
MAGIC, VERSION = b'AD', 1
JOIN, HEARTBEAT, TASK, RESULT, ACK, WELCOME, STOP = range(1, 8)
NAMES = dict(zip(range(1, 8), ['WORKER_JOIN', 'HEARTBEAT', 'TASK_DISPATCH',
    'TASK_RESULT', 'ACK_RESULT', 'WELCOME', 'STOP']))
LIMIT = 512  # Whole application datagram, including our 24-byte header.

def encode(kind, run, worker=0, task=0, attempt=0, payload=b''):
    if kind not in NAMES or len(payload) + HEADER.size > LIMIT:
        raise ValueError('invalid type or oversized packet')
    return HEADER.pack(MAGIC, VERSION, kind, run, task, worker, attempt,
                       len(payload), zlib.crc32(payload)) + payload

def decode(data):
    if not HEADER.size <= len(data) <= LIMIT:
        raise ValueError('invalid packet size')
    magic, version, kind, run, task, worker, attempt, length, crc = HEADER.unpack_from(data)
    payload = data[HEADER.size:]
    if (magic != MAGIC or version != VERSION or kind not in NAMES or
            length != len(payload) or crc != zlib.crc32(payload)):
        raise ValueError('invalid framing or checksum')
    expected = {TASK: 8, RESULT: 32}.get(kind, 0)
    if len(payload) != expected:
        raise ValueError('invalid message body length')
    if worker == 0 or (kind in (TASK, RESULT, ACK) and (task == 0 or attempt == 0)) or (kind not in (TASK, RESULT, ACK) and (task != 0 or attempt != 0)):
        raise ValueError('invalid message identifiers')
    return dict(kind=kind, run=run, worker=worker, task=task, attempt=attempt, payload=payload)

class Wire:
    def __init__(self, sock, path):
        self.sock = sock
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.log = open(path, 'w', encoding='utf-8', buffering=1)

    def record(self, direction, data, address):
        row = dict(timestamp_ns=time.time_ns(), monotonic_ns=time.monotonic_ns(),
                   direction=direction, address=list(address), bytes=len(data), hex=data.hex())
        try:
            p = decode(data)
            row.update({k: v for k, v in p.items() if k != 'payload'})
            row['message'] = NAMES[p['kind']]
        except ValueError as exc:
            row['error'] = str(exc)
        self.log.write(json.dumps(row) + '\n')

    def send(self, address, **packet):
        data = encode(**packet)
        self.sock.sendto(data, address)
        self.record('sent', data, address)

    def receive(self):
        data, address = self.sock.recvfrom(65535)
        self.record('received', data, address)
        return decode(data), address
