import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import audit
import pyarrow as pa

class AuditTest(unittest.TestCase):
    def test_missing_denominator(self):
        self.assertIsNone(audit.ratio(0, 0)["percent"])

    def test_changed_data(self):
        folder = audit.HERE.parent / "climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID"
        original = audit.pq.read_table
        def mutate(path, **kwargs):
            table = original(path, **kwargs)
            rows = table.to_pylist()
            if path.stem == "claims":
                rows[0]["evidence_block_ids"] = ["UNKNOWN"]
                rows.append(dict(rows[1], id="duplicate"))
            elif path.stem == "facets":
                rows = []
            elif path.stem == "relationships":
                rows = [r for r in rows if r["relationship_type"] != "FROM"]
            return pa.Table.from_pylist(rows, schema=table.schema)
        with tempfile.TemporaryDirectory() as tmp, patch.object(audit.pq,"read_table",mutate):
            report=audit.audit(folder,Path(tmp),{}, {},2026,5)
            self.assertEqual(report["consistency"]["count"],0)
            self.assertEqual(report["completeness"]["count"],0)
            self.assertEqual(report["redundancy"]["count"],1)
            self.assertLess(report["accuracy"]["resolvable"]["percent"],100)
            self.assertEqual(report["timeliness"]["recent_stored_year_screen"]["count"],2)
            self.assertIsNone(report["accuracy"]["pilot_support"]["percent"])

if __name__ == "__main__":
    unittest.main()
