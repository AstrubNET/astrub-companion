"""Dofus 3.8 HDV observations reduced from the user's Teinture capture."""

import json
from pathlib import Path
import tempfile
import unittest

from test_dofus37_market import field, load_companion, varint


# Teinture Magique Bleutée (1688): the 3.8 response uses kjo, with the
# requested item in field 3 and each variant's lot prices in field 2.
PRICE_REQUEST = bytes.fromhex("08980d1001")  # kin
PRICE_RESPONSE = bytes.fromhex(
    "0846121308bd361209cd96b102bf9a0c0000184628980d18980d"
)  # kjo: x1=5,000,013; x10=199,999; x100/x1000 absent
OTHER_RESPONSE = bytes.fromhex(
    "0846121308bc361209f033fe9a04c0843d00184628970d18970d"
)  # Teinture Magique Verdâtre (1687)


class Market38Tests(unittest.TestCase):
    def test_real_capture_prices_on_both_platforms(self):
        for platform in ("macos", "windows"):
            with self.subTest(platform=platform), tempfile.TemporaryDirectory() as directory:
                module = load_companion(platform)
                self.assertEqual(module.decode_kjo_market_view(PRICE_RESPONSE),
                                 (1688, [(1, 5000013), (10, 199999)]))
                companion = module.Companion({
                    "queue_path": str(Path(directory) / "queue.sqlite3"),
                    "server_id": 3,
                    "device_id": "test-device",
                })
                companion.flush = lambda: None
                companion.handle("in", "kjo", PRICE_RESPONSE)
                self.assertEqual(companion.queue.db.execute("SELECT COUNT(*) FROM pending").fetchone()[0], 0)
                companion.handle("out", "kin", PRICE_REQUEST)
                companion.handle("in", "kjo", OTHER_RESPONSE)
                self.assertEqual(companion.queue.db.execute("SELECT COUNT(*) FROM pending").fetchone()[0], 0)
                companion.handle("in", "kjo", PRICE_RESPONSE)
                events = [json.loads(row[0]) for row in companion.queue.db.execute("SELECT payload FROM pending")]
                self.assertEqual([(e["item_id"], e["quantity"], e["price"]) for e in events],
                                 [(1688, 1, 5000013), (1688, 10, 199999)])
                companion.queue.db.close()

    def test_minimum_across_variants_and_reject_truncated_response(self):
        for platform in ("macos", "windows"):
            with self.subTest(platform=platform):
                module = load_companion(platform)
                details = [
                    field(1, 6973) + field(2, b"".join(map(varint, (5000013, 250000, 0, 0)))),
                    field(1, 6974) + field(2, b"".join(map(varint, (6000000, 199999, 300000, 0)))),
                ]
                response = field(1, 70) + b"".join(field(2, d) for d in details) + field(3, 1688)
                self.assertEqual(module.decode_kjo_market_view(response),
                                 (1688, [(1, 5000013), (10, 199999), (100, 300000)]))
                self.assertEqual(module.decode_kjo_market_view(response[:-1]), (None, None))
                self.assertEqual(module.decode_kjo_market_view(field(1, 70) + field(3, 1688)), (1688, []))


if __name__ == "__main__":
    unittest.main()
