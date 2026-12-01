import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from protocol import encode, decode, TASK, HEADER

class PacketTests(unittest.TestCase):
    def test_roundtrip_and_limit(self):
        self.assertEqual(HEADER.size, 24)
        data = encode(TASK, 361001, 4, 1000, 2, b'x'*488)
        self.assertEqual(len(data), 512)
        p = decode(encode(TASK, 361001, 4, 1000, 2, b'12345678'))
        self.assertEqual((p['run'], p['worker'], p['task'], p['attempt']), (361001,4,1000,2))
        with self.assertRaises(ValueError):
            encode(TASK, 1, payload=b'x'*489)

    def test_corruption_and_framing(self):
        packet = encode(TASK, 361001, 1, 1, 1, payload=b'abcdefgh')
        for broken in (packet[:-1], packet+b'x', b'x', packet[:-1]+b'X', b'XX'+packet[2:]):
            with self.assertRaises(ValueError):
                decode(broken)

    def test_body_schema_and_identifiers(self):
        for packet in (encode(TASK, 1, 1, 1, 1, b'bad'),
                       encode(TASK, 1, 0, 1, 1, b'12345678')):
            with self.assertRaises(ValueError):
                decode(packet)

if __name__ == '__main__':
    unittest.main()
