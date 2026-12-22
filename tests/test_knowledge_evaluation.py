import csv
import unittest
from math import comb

from knowledge_evaluation.graphs import GROUPS, ROOT, SURFACE, ATMOSPHERE, RETAINED, groups
from knowledge_evaluation.references import coverage, references


class TestEvaluation(unittest.TestCase):
    def test_retrieved_claim_lost_before_synthesis(self):
        from knowledge_evaluation.results import trace
        report = {
            "claim_candidates": [{"claim_id":"a"},{"claim_id":"b"}],
            "paths": [{"claim_ids":["a"]},{"claim_ids":["b"]}],
            "synthesis_package": {"paths":[{"claim_ids":["a"]}]},
            "source_blocks": {"a":["passage"]},
            "synthesis": {"items":[{"support_claim_ids":["a"]}]},
        }
        self.assertEqual(trace(report,"b"),[2,[2],False,False,False])
        self.assertEqual(trace(report,"a"),[1,[1],True,True,True])
        self.assertEqual(trace(report,"missing"),[None,[],False,False,False])

    def test_partitions(self):
        for region in GROUPS:
            plan = groups(region)
            for a,b in [(SURFACE, ATMOSPHERE),("shared_publications","region_exclusive")]:
                self.assertFalse(set(plan[a]) & set(plan[b]))
                self.assertEqual(sorted(plan[a]+plan[b]),plan["all_papers"])
        bsh = groups("BSH")
        self.assertEqual(sorted(bsh[RETAINED]+bsh["withheld_station_basin_and_monsoon_studies"]),list(range(1,13)))

    def test_alternative_and_joint_requirements(self):
        refs = [["A","B"],["C"]]
        for ids,status in [({"A","B"},"partial"),({"B","C"},"full"),(set(),"none")]:
            self.assertEqual(coverage(refs,ids),status)
        self.assertEqual(coverage([],set()),"negative control")

    def test_published_evidence(self):
        for region in GROUPS:
            folder = ROOT/region
            with (folder/"scientific_relationships.csv").open(encoding="utf8") as f:
                claims = {row["claim"]:row for row in csv.DictReader(f)}
            with (folder/"coverage.csv").open(encoding="utf8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows),15)
            for row in rows:
                req = references(region)[row["id"]]
                for name,members in groups(region).items():
                    active = {key for key,v in claims.items() if int(v["paper"][1:]) in members}
                    self.assertEqual(row[name],coverage(req,active))
                for alternatives in req:
                    for key in alternatives:
                        self.assertTrue(claims[key]["source_blocks_and_pages"])
            with (folder/"equal_size_baselines.csv").open() as f:
                samples = [r for r in csv.DictReader(f) if r["operation"]=="partition"]
            self.assertEqual(len(samples),comb(12,len(groups(region)[SURFACE])))


if __name__=="__main__":
    unittest.main()
