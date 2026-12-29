import json
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "d-builder" / "scripts"))
import build  # noqa: E402
import review  # noqa: E402

EXAMPLE = ROOT / "examples" / "expense-tracker"


class BuildTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.dir = Path(temp.name)
        for name in ("plan.json", "erd.json"):
            shutil.copy(EXAMPLE / name, self.dir / name)

    def edit(self, name, change):
        path = self.dir / name
        data = json.loads(path.read_text(encoding="utf-8"))
        change(data)
        path.write_text(json.dumps(data), encoding="utf-8")

    def assert_rejected(self, message):
        with self.assertRaises(ValueError) as caught:
            build.build(self.dir / "plan.json")
        self.assertIn(message, str(caught.exception))

    def test_example_builds(self):
        page = build.build(self.dir / "plan.json").read_text(encoding="utf-8")
        self.assertIn("Pocket Ledger", page)
        self.assertNotIn("__PLAN_JSON__", page)

    def test_plan_text_cannot_close_the_script_tag(self):
        self.edit("plan.json", lambda p: p.update(summary="</script><b>x"))
        page = build.build(self.dir / "plan.json").read_text(encoding="utf-8")
        self.assertNotIn("</script><b>x", page)

    def test_task_needs_a_check(self):
        def change(p):
            p["modules"][0]["features"][0]["tasks"][0]["check"] = ""
        self.edit("plan.json", change)
        self.assert_rejected("not an atomic task")

    def test_dependency_cycle(self):
        def change(p):
            p["modules"][0]["features"][0]["tasks"][0]["depends"] = ["T3"]
        self.edit("plan.json", change)
        self.assert_rejected("dependency cycle")

    def test_quote_must_come_from_the_request(self):
        def change(p):
            p["analysis"]["ideas"][0]["quote"] = "invented words"
        self.edit("plan.json", change)
        self.assert_rejected("not verbatim")

    def test_dead_button(self):
        def change(p):
            p["ui"]["screens"][0]["html"] += "<button>Nothing</button>"
        self.edit("plan.json", change)
        self.assert_rejected("does nothing")

    def test_recolouring_is_not_a_direction(self):
        self.edit("plan.json", lambda p: p["ui"]["styles"][1].pop("screens"))
        self.assert_rejected("needs its own markup")

    def test_design_direction_is_required(self):
        self.edit("plan.json", lambda p: p["ui"].pop("design"))
        self.assert_rejected("ui.design")

    def test_unknown_icon(self):
        def change(p):
            p["ui"]["screens"][0]["html"] += "{{icon:nope}}"
        self.edit("plan.json", change)
        self.assert_rejected("unknown icon")

    def test_dead_button_in_a_direction(self):
        def change(p):
            p["ui"]["styles"][1]["screens"]["home"] += "<button>Nothing</button>"
        self.edit("plan.json", change)
        self.assert_rejected("does nothing")

    def test_relation_to_unknown_column(self):
        relation = {"from": "expenses.id", "to": "missing.id", "cardinality": "n-1",
                    "onDelete": "restrict", "meaning": "x"}
        self.edit("erd.json", lambda e: e.update(relations=[relation]))
        self.assert_rejected("unknown column")

    def test_review_server_accepts_one_valid_confirmation(self):
        build.build(self.dir / "plan.json")
        server = review.make_server(self.dir / "plan.json", "secret", port=0)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        base = f"http://127.0.0.1:{server.server_port}"

        def post(token, body, headers=None):
            request = urllib.request.Request(f"{base}/approve?t={token}", body.encode(), headers or {})
            try:
                return urllib.request.urlopen(request, timeout=5).status
            except urllib.error.HTTPError as error:
                return error.code

        good = "D-BUILDER APPROVE\nplan: Pocket Ledger\nversion: 1\nallow: none"
        self.assertEqual(post("wrong", good), 404)
        self.assertEqual(post("secret", good, {"Host": "evil.example"}), 404)
        self.assertEqual(post("secret", good.replace("version: 1", "version: 0")), 409)
        self.assertFalse((self.dir / "approval.txt").exists())
        self.assertEqual(post("secret", good), 200)
        thread.join(5)
        self.assertFalse(thread.is_alive())
        self.assertEqual((self.dir / "approval.txt").read_text(encoding="utf-8"), good + "\n")


if __name__ == "__main__":
    unittest.main()
