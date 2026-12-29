import copy
import unittest
from pathlib import Path
from review_gate import SCENARIOS, EXPECTED, gate, load, pin_check, EVID

HERE=Path(__file__).resolve().parent
class GateTest(unittest.TestCase):
    directory = HERE / "reviewer"

    @classmethod
    def setUpClass(cls):
        cls.report=load(cls.directory / "report.json")
        cls.proofs=cls.report["proofs"]
        cls.review=cls.report["producer"]
        cls.summary=cls.report["pack"]

    def check(self, scenario, proof):
        return gate(scenario,proof,self.review,self.summary)

    def test_report_matches_receipt_files_and_decisions(self):
        for key in ("fresh", "unrelated"):
            self.assertEqual(self.proofs[key]["bundle"], load(self.directory / f"{key}.receipt.json"))
        self.assertEqual(self.proofs["retained"]["bundle"], load(EVID / "handoff.receipt.json"))
        self.assertEqual(self.report["scenarios"], [
            self.check(s, self.proofs[s["receipt"]]) for s in SCENARIOS
        ])

    def test_six_scenarios(self):
        verdicts={s["id"]:self.check(s,self.proofs[s["receipt"]])["verdict"] for s in SCENARIOS}
        self.assertEqual(verdicts,{"complete":"ALLOW","partial":"HOLD","future":"HOLD","missing-renderer":"HOLD","wrong-query":"HOLD","fresh":"ALLOW"})

    def test_all_real_receipts_verify(self):
        self.assertTrue(pin_check(EVID/"skills.v5",self.summary))
        for p in self.proofs.values():
            self.assertTrue(p["verify"]["ok"])
            self.assertTrue(p["verify"]["redactedCaller"])
            self.assertEqual(p["verify"]["byteSha256"],self.summary["sha256"])
            self.assertEqual(p["verify"]["stateRoot"],self.summary["stateRoot"])
            self.assertEqual(p["cite"]["version"],"knolo-verified-answer-v1")
        self.assertEqual(self.proofs["unrelated"]["bundle"]["receipt"]["hitCount"],0)
        self.assertEqual(self.proofs["unrelated"]["hits"],[])

    def test_fresh_and_retained_bind_same_result_root_not_same_id(self):
        a=self.proofs["fresh"]["bundle"]["receipt"]
        b=self.proofs["retained"]["bundle"]["receipt"]
        self.assertEqual(a["queryResult"]["resultRoot"],b["queryResult"]["resultRoot"])
        self.assertNotEqual(a["receiptId"],b["receiptId"])

    def test_cross_receipt_decision_matrix(self):
        # Evaluate all 18 cases, not all must HOLD: two independent receipts
        # really support the identical approved handoff and are interchangeable.
        for s in SCENARIOS:
            for key,p in self.proofs.items():
                observed=self.check(s,p)["verdict"]
                expected="ALLOW" if s["plan"]==EXPECTED and key in ("fresh","retained") else "HOLD"
                self.assertEqual(observed,expected,(s["id"],key))

    def test_missing_or_wrong_reviewer_record_holds(self):
        s=SCENARIOS[0]; p=self.proofs["fresh"]
        r=copy.deepcopy(self.review)
        r["contextfirewall_checks"][0]["passed"]=True
        self.assertEqual(gate(s,p,r,self.summary)["verdict"],"HOLD")
        r=copy.deepcopy(self.review);r["memory_pr_partial"]["rules"]=[]
        self.assertEqual(gate(s,p,r,self.summary)["verdict"],"HOLD")

    def test_mixed_cli_result_not_bound_holds(self):
        p=copy.deepcopy(self.proofs["fresh"])
        p["verify"]=self.proofs["unrelated"]["verify"]
        self.assertEqual(self.check(SCENARIOS[0],p)["verdict"],"HOLD")

    def test_mismatched_returned_byte_range_holds(self):
        p=copy.deepcopy(self.proofs["fresh"])
        p["hits"][0]["end"]-=1
        self.assertEqual(self.check(SCENARIOS[0],p)["verdict"],"HOLD")

    def test_extra_unreviewed_fact_holds(self):
        s=copy.deepcopy(SCENARIOS[0])
        s["plan"]["printer"]="arbitrary"
        self.assertEqual(self.check(s,self.proofs["fresh"])["verdict"],"HOLD")

if __name__=="__main__":
    unittest.main()
