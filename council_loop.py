"""Isolated AI council queue loop with checkpoints, verifier gates and approval ledger.
No provider calls or external actions are performed by default.
"""
from __future__ import annotations
import json, os, hashlib, tempfile
from pathlib import Path
from datetime import datetime, timezone
from typing import Any

ROOT = Path(__file__).resolve().parent
DEFAULT_STATE = ROOT / "council_state.json"
DEFAULT_LEDGER = ROOT / "council_approval_ledger.jsonl"
APPROVAL_GATES = {"spend", "live_payment", "real_otp", "real_whatsapp", "send", "post",
                  "secret_value", "production_release", "destructive_db", "worker_reload"}

def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()

def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def atomic_write(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name, dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
            f.flush(); os.fsync(f.fileno())
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

class CouncilQueue:
    def __init__(self, state_path: Path = DEFAULT_STATE, ledger_path: Path = DEFAULT_LEDGER):
        self.state_path, self.ledger_path = Path(state_path), Path(ledger_path)
        if self.state_path.exists():
            self.state = json.loads(self.state_path.read_text(encoding="utf-8"))
        else:
            self.state = {"schema": 1, "paused": False, "jobs": []}
            self.save()

    def save(self):
        atomic_write(self.state_path, self.state)

    def ledger(self, event: dict):
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)
        with self.ledger_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"at": utcnow(), **event}, ensure_ascii=False) + "\n")

    def enqueue(self, task: str, owner: str, deadline: str, acceptance: list[str],
                gate: str | None = None, payload: dict | None = None) -> str:
        if not task.strip() or not owner.strip() or not deadline.strip() or not acceptance:
            raise ValueError("task, owner, deadline and acceptance criteria are required")
        if gate in APPROVAL_GATES:
            status = "awaiting_mayank_approval"
        else:
            status = "queued"
        job = {"job_id": digest([task, owner, deadline, utcnow()])[:16], "task": task,
               "owner": owner, "deadline": deadline, "acceptance": acceptance,
               "gate": gate, "status": status, "checkpoint": "enqueued",
               "attempt": 0, "max_revisions": 1, "payload": payload or {},
               "created_at": utcnow(), "updated_at": utcnow(), "next_action": "research",
               "external_action": False}
        self.state["jobs"].append(job); self.save()
        self.ledger({"job_id": job["job_id"], "event": "enqueue", "status": status,
                     "owner": owner, "gate": gate, "artifact_hash": digest(job)})
        return job["job_id"]

    def get(self, job_id: str) -> dict:
        for job in self.state["jobs"]:
            if job["job_id"] == job_id: return job
        raise KeyError(job_id)

    def transition(self, job_id: str, status: str, checkpoint: str, next_action: str,
                   evidence: dict | None = None):
        allowed = {"queued", "research", "council_packet", "building", "review", "verify",
                   "accepted", "revise", "park_review", "awaiting_mayank_approval",
                   "parked_resource", "checkpointed_worker_offline", "cancelled"}
        if status not in allowed: raise ValueError("unknown state")
        job = self.get(job_id)
        if self.state.get("paused") and status not in {"checkpointed_worker_offline", "cancelled"}:
            raise RuntimeError("queue paused; resume explicitly")
        if status == "accepted" and not verifier(evidence or {}):
            status, next_action = "park_review", "repair_failed_assertions"
        if status == "revise":
            job["attempt"] += 1
            if job["attempt"] > job["max_revisions"]:
                status, next_action = "park_review", "owner_review"
        job.update(status=status, checkpoint=checkpoint, next_action=next_action,
                   evidence=evidence or {}, updated_at=utcnow())
        self.save()
        self.ledger({"job_id": job_id, "event": "transition", "status": status,
                     "checkpoint": checkpoint, "next_action": next_action,
                     "evidence_hash": digest(evidence or {})})
        return job

    def pause(self, reason: str = "operator_pause"):
        self.state.update(paused=True, pause_reason=reason, paused_at=utcnow())
        for job in self.state["jobs"]:
            if job["status"] in {"queued", "research", "council_packet", "building", "review", "verify"}:
                job.update(status="checkpointed_worker_offline", checkpoint=job.get("checkpoint",""), updated_at=utcnow())
        self.save(); self.ledger({"event":"pause","reason":reason})

    def resume(self, code_hash: str, expected_hash: str):
        if not code_hash or code_hash != expected_hash:
            raise RuntimeError("resume blocked: code/config hash mismatch")
        self.state["paused"] = False; self.state["resumed_at"] = utcnow()
        for job in self.state["jobs"]:
            if job["status"] == "checkpointed_worker_offline":
                job.update(status="queued", next_action="rerun_verifier_then_continue", updated_at=utcnow())
        self.save(); self.ledger({"event":"resume","code_hash":code_hash})
        return True

    def council_decision(self, job_id: str, packet: dict):
        required = ["alternatives", "counterproposal", "strongest_objection", "evidence",
                    "free_fit", "robustness", "owner", "deadline", "next_step"]
        missing = [k for k in required if k not in packet or packet[k] in (None, "", [])]
        if missing:
            return self.transition(job_id, "park_review", "incomplete_council_packet",
                                   "request_missing_packet_fields", {"missing":missing})
        if len(packet["alternatives"]) < 2:
            return self.transition(job_id, "park_review", "alternatives_missing",
                                   "request_second_alternative", {"assertions":["two_alternatives"]})
        packet["packet_hash"] = digest(packet)
        return self.transition(job_id, "building", "council_packet_saved",
                               "build_selected_option", {"council_packet":packet,
                               "assertions":["two_alternatives","counterproposal","strongest_objection",
                                             "evidence_ranked","free_fit","robustness","owner_deadline"]})

    def request_approval(self, job_id: str, action: str, artifact_hash: str):
        if action not in APPROVAL_GATES: raise ValueError("not a protected action")
        self.ledger({"job_id":job_id,"event":"approval_requested","action":action,
                     "artifact_hash":artifact_hash,"owner":"Mayank"})
        self.get(job_id).update(status="awaiting_mayank_approval", gate=action,
                                artifact_hash=artifact_hash, updated_at=utcnow())
        self.save()

    def approve(self, job_id: str, action: str, artifact_hash: str, approved_by: str):
        if approved_by != "Mayank": raise PermissionError("only Mayank can approve protected action")
        job = self.get(job_id)
        if job.get("gate") != action or job.get("artifact_hash") != artifact_hash:
            raise PermissionError("approval scope/version mismatch")
        job.update(status="queued", approval={"approved_by":approved_by,"action":action,
                   "artifact_hash":artifact_hash,"at":utcnow()}, updated_at=utcnow())
        self.save()
        self.ledger({"job_id":job_id,"event":"approval_granted","action":action,
                     "artifact_hash":artifact_hash,"approved_by":approved_by})
        return True

def verifier(evidence: dict) -> bool:
    """Fail closed: all listed assertions must explicitly pass."""
    assertions = evidence.get("assertions")
    if not isinstance(assertions, dict) or not assertions: return False
    hard = ["tests_green", "secret_scan_clean", "pii_scan_clean", "test_mode",
            "no_unapproved_external_action", "resource_budget_ok", "evidence_attached"]
    return all(assertions.get(key) is True for key in hard)

if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser(description="Safe local council queue CLI")
    p.add_argument("command",choices=["status","pause","resume"])
    p.add_argument("--code-hash",default=""); p.add_argument("--expected-hash",default="")
    args=p.parse_args(); q=CouncilQueue()
    if args.command=="pause": q.pause(); print("paused with persisted checkpoints")
    elif args.command=="resume": q.resume(args.code_hash,args.expected_hash); print("resumed after hash check")
    else: print(json.dumps({"paused":q.state["paused"],"jobs":q.state["jobs"]},indent=2))
