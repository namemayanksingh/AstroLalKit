import json, tempfile, unittest
from pathlib import Path
from council_loop import CouncilQueue, verifier

class CouncilLoopTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.q = CouncilQueue(root/"state.json", root/"ledger.jsonl")
    def tearDown(self): self.tmp.cleanup()

    def job(self, gate=None):
        return self.q.enqueue("Implement safe internal task", "ChatGPT", "2026-12-21",
                              ["unit tests pass", "verifier assertions pass"], gate=gate)

    def test_enqueue_and_checkpoint_persist(self):
        jid=self.job()
        self.q.transition(jid,"research","sources_collected","write_council_packet")
        self.q=CouncilQueue(self.q.state_path,self.q.ledger_path)
        self.assertEqual(self.q.get(jid)["checkpoint"],"sources_collected")
        self.assertEqual(self.q.get(jid)["status"],"research")

    def test_pause_resume_hash_gate(self):
        jid=self.job()
        self.q.transition(jid,"building","patch_checkpoint","review")
        self.q.pause("test_pause")
        self.assertEqual(self.q.get(jid)["status"],"checkpointed_worker_offline")
        with self.assertRaises(RuntimeError): self.q.resume("bad","expected")
        self.q.resume("abc123","abc123")
        self.assertEqual(self.q.get(jid)["status"],"queued")
        self.assertEqual(self.q.get(jid)["next_action"],"rerun_verifier_then_continue")

    def test_approval_protected_action(self):
        jid=self.job("spend")
        self.assertEqual(self.q.get(jid)["status"],"awaiting_mayank_approval")
        h="artifact-hash"
        self.q.request_approval(jid,"spend",h)
        with self.assertRaises(PermissionError): self.q.approve(jid,"spend",h,"Claude")
        with self.assertRaises(PermissionError): self.q.approve(jid,"spend","wrong","Mayank")
        self.q.approve(jid,"spend",h,"Mayank")
        self.assertEqual(self.q.get(jid)["status"],"queued")

    def test_council_packet_requires_alternatives_and_objection(self):
        jid=self.job()
        result=self.q.council_decision(jid,{"alternatives":["A"],"counterproposal":"B"})
        self.assertEqual(result["status"],"park_review")
        self.assertIn("missing",result["evidence"])

    def test_verifier_fail_closed(self):
        self.assertFalse(verifier({}))
        self.assertFalse(verifier({"assertions":{"tests_green":True}}))
        good={"assertions":{k:True for k in ["tests_green","secret_scan_clean","pii_scan_clean","test_mode","no_unapproved_external_action","resource_budget_ok","evidence_attached"]}}
        self.assertTrue(verifier(good))

    def test_acceptance_downgrades_failed_verification(self):
        jid=self.job()
        r=self.q.transition(jid,"accepted","claimed_pass","next",{"assertions":{"tests_green":True}})
        self.assertEqual(r["status"],"park_review")
        self.assertEqual(r["next_action"],"repair_failed_assertions")

    def test_revision_limit_parks(self):
        jid=self.job()
        self.q.transition(jid,"revise","revise1","build_again")
        r=self.q.transition(jid,"revise","revise2","build_again")
        self.assertEqual(r["status"],"park_review")

    def test_ledger_has_events_no_sensitive_payload(self):
        jid=self.job()
        lines=self.q.ledger_path.read_text().splitlines()
        self.assertTrue(any(json.loads(x)["event"]=="enqueue" for x in lines))
        self.assertNotIn("birth_date",self.q.ledger_path.read_text())

if __name__ == "__main__": unittest.main(verbosity=2)
