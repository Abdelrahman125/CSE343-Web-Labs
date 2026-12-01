"""Deterministic stateless task: SHA-256 of a specified integer range."""
import hashlib
import struct

TASK_BODY = struct.Struct('!II')  # start, count

def calculate(payload):
    start, count = TASK_BODY.unpack(payload)
    if not 1 <= count <= 100000:
        raise ValueError('invalid count')
    h = hashlib.sha256()
    for number in range(start, start + count):
        h.update(struct.pack('!Q', number))
    return h.digest()
