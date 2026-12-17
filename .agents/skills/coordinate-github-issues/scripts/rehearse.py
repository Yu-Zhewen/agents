"""Offline examples of routing, recovery and label decisions. No live adapters."""

import json
import sqlite3
import unittest
from contextlib import closing
from pathlib import Path


def route(event, *, authorized, generated, cutoff, bindings, available,
          owner_ids=(), accept_edits=False):
    """Return a preview only. All inputs below are fictional."""
    if event["author"] not in authorized or event["created"] <= cutoff:
        return "ignore"
    if event["id"] in generated or event.get("automated"):
        return "ignore"
    if event.get("claimed"):
        return "flag edit" if event.get("changed") else "already claimed"
    if not event["open"] or event["issue"] not in bindings or event.get("locked"):
        return "review"
    if event["edited"] and not (accept_edits and event["author"] in owner_ids
                                and event.get("editor") == event["author"]
                                and event.get("revision_matches") is True):
        return "review"
    target = bindings[event["issue"]]
    if target == "coordinator":
        return "answer here"
    return target if target in available else "queue"


def preview(event, *, live=False, private=False, verified=False,
            enabled=False, since=None, owner_ids=(), accept_edits=False, **options):
    """Simulate a route after identity checks. This never performs an action."""
    destination = route(event, owner_ids=owner_ids, accept_edits=accept_edits, **options)
    if destination in {"ignore", "review", "queue", "flag edit", "already claimed"}:
        return destination, None
    if not verified:
        return "review", None
    if not live:
        return destination, "dry-run"
    if (private and enabled and since is not None and event["created"] > since
            and event["author"] in owner_ids):
        return destination, "user"
    return destination, "discussion"


def labels(observations, *, now, lifetime, stopped=False, decisions=()):
    """Each observation is the latest state and original timestamp for one path."""
    fresh = any(
        state in {"work", "job"} and 0 <= now - timestamp <= lifetime
        for state, timestamp in observations
    )
    activity = "running" if fresh else ("paused" if stopped else "unverified")
    return {activity, "waiting-for-instructions"} if decisions else {activity}


def claim(db, route_key, direction, source):
    """A new claim commits before any simulated delivery. No retries on conflict."""
    with db:
        result = db.execute(
            "INSERT INTO claims(route, direction, source) VALUES (?, ?, ?) "
            "ON CONFLICT(route, direction, source) DO NOTHING",
            (route_key, direction, source),
        )
    return result.rowcount == 1


class Rehearsal(unittest.TestCase):
    def setUp(self):
        self.event = dict(author="owner", created=20, id=11, issue="handbook",
                          edited=False, open=True)
        self.options = dict(authorized={"owner"}, generated={12}, cutoff=10,
                            bindings={"shared": "coordinator", "handbook": "editor",
                                      "index": "indexer"}, available={"editor"})

    def test_blank_map_cannot_enable_actions(self):
        path = Path(__file__).resolve().parents[1] / "assets" / "project-map.example.json"
        config = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(config["mode"], "dry-run")
        self.assertEqual(config["authorizedCommentAuthorIds"], [])
        self.assertIsNone(config["monitor"]["instructionsAfterUtc"])
        self.assertTrue(config["permissions"])
        self.assertTrue(all(value is False for value in config["permissions"].values()))
        for row in [config["coordinator"], *config["workstreams"]]:
            self.assertEqual(row["instructionAuthorIds"], [])
            self.assertIsNone(row["threadId"])
            self.assertIsNone(row["issueId"])

    def test_shared_and_worker_routes(self):
        self.assertEqual(route(self.event, **self.options), "editor")
        self.assertEqual(route(dict(self.event, issue="shared"), **self.options),
                         "answer here")
        self.assertEqual(route(dict(self.event, issue="index"), **self.options), "queue")

    def test_unsafe_and_old_events_are_never_forwarded(self):
        for change in (dict(author="stranger"), dict(id=12), dict(created=10)):
            self.assertEqual(route(dict(self.event, **change), **self.options), "ignore")
        for change in (dict(edited=True), dict(open=False), dict(issue="unmapped")):
            self.assertEqual(route(dict(self.event, **change), **self.options), "review")

    def test_active_chat_without_work_and_stale_observations(self):
        for observation in (("chat", 10), ("work", 2), ("job", 11)):
            self.assertEqual(labels([observation], now=10, lifetime=5), {"unverified"})

    def test_route_grants_and_cutoff(self):
        grants = dict(self.options, owner_ids={"owner"}, live=True, private=True,
                      verified=True, enabled=True, since=15)
        for issue, destination in (("shared", "answer here"), ("handbook", "editor")):
            event = dict(self.event, issue=issue)
            self.assertEqual(preview(event, **grants), (destination, "user"))
            for change in (dict(enabled=False), dict(owner_ids=set()), dict(since=None),
                           dict(since=20), dict(private=False)):
                self.assertEqual(preview(event, **{**grants, **change}),
                                 (destination, "discussion"))
            self.assertEqual(preview(event, **dict(grants, verified=False)), ("review", None))
            self.assertEqual(preview(event, **dict(grants, live=False)), (destination, "dry-run"))
        for change in (dict(automated=True), dict(author="stranger"), dict(id=12)):
            self.assertEqual(preview(dict(self.event, **change), **grants), ("ignore", None))

    def test_preclaim_and_later_edits(self):
        grants = dict(self.options, owner_ids={"owner"}, live=True, private=True,
                      verified=True, enabled=True, since=15, accept_edits=True)
        event = dict(self.event, edited=True, editor="owner", revision_matches=True)
        self.assertEqual(preview(event, **grants), ("editor", "user"))
        for change in (dict(editor="other"), dict(editor=None), dict(revision_matches=False)):
            self.assertEqual(preview(dict(event, **change), **grants), ("review", None))
        self.assertEqual(preview(dict(event, created=12), **grants), ("editor", "discussion"))
        self.assertEqual(preview(dict(event, claimed=True), **grants), ("already claimed", None))
        self.assertEqual(preview(dict(event, claimed=True, changed=True), **grants),
                         ("flag edit", None))

    def test_coordinator_crash_after_action(self):
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE claims(route, direction, source, "
                       "PRIMARY KEY (route, direction, source))")
            self.assertTrue(claim(db, "shared", "local", 21))
            self.assertFalse(claim(db, "shared", "local", 21))
            self.assertTrue(claim(db, "shared", "to-issue", 21))

    def test_live_job_survives_an_idle_chat_and_a_blocked_path(self):
        paths = [("idle", 10), ("blocked", 10), ("job", 9)]
        self.assertEqual(labels(paths, now=10, lifetime=5, decisions=["scope"]),
                         {"running", "waiting-for-instructions"})
        self.assertEqual(labels(paths, now=10, lifetime=5), {"running"})

    def test_last_decision_clears_independently_of_a_stop(self):
        pending = {"scope", "format"}
        pending.remove("scope")
        self.assertEqual(labels([], now=10, lifetime=5, stopped=True, decisions=pending),
                         {"paused", "waiting-for-instructions"})
        pending.remove("format")
        self.assertEqual(labels([], now=10, lifetime=5, stopped=True, decisions=pending),
                         {"paused"})

    def test_crash_between_sending_and_recording_a_receipt(self):
        # Simulate a receiver that kept a copy even when the writer lost its reply.
        deliveries = []
        key = ("handbook", "to-worker", 11)
        with closing(sqlite3.connect(":memory:")) as db:
            db.execute("CREATE TABLE claims(route, direction, source, receipt, "
                       "PRIMARY KEY (route, direction, source))")
            if claim(db, *key):
                deliveries.append("sample-correlation")
            self.assertFalse(db.in_transaction)
            snapshot = "\n".join(db.iterdump())

        # Restore only the synthetic ledger. A live relay needs durable storage.
        with closing(sqlite3.connect(":memory:")) as db:
            db.executescript(snapshot)
            if claim(db, *key):
                deliveries.append("duplicate")
            self.assertEqual(deliveries, ["sample-correlation"])
            self.assertIsNone(db.execute("SELECT receipt FROM claims").fetchone()[0])
            with db:
                db.execute("UPDATE claims SET receipt=? WHERE route=? AND direction=? "
                           "AND source=?", ("found", *key))
            self.assertFalse(claim(db, *key))
            self.assertTrue(claim(db, "handbook", "to-issue", 11))
            self.assertFalse(claim(db, "handbook", "to-issue", 11))


if __name__ == "__main__":
    unittest.main(verbosity=2)
