"""Exercise the CLI in disposable checkouts, never the active register."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class MailboxTest(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        root = Path(work.name)
        self.script = root / "mailbox.py"
        shutil.copyfile(Path(__file__).with_name("mailbox.py"), self.script)
        self.index = root / ".local" / "INDEX.md"
        self.request = ("post", "Reviewer", "Engineer", "Check boundary", "Review chat · α")

    def cli(self, *args, error=False):
        result = subprocess.run([sys.executable, self.script, *args], capture_output=True,
                                encoding="utf-8", timeout=30)
        self.assertEqual(result.returncode == 0, not error, result.stderr or result.stdout)
        return (result.stderr if error else result.stdout).strip()

    def test_setup_and_read_only_list(self):
        self.assertIn("Mailbox missing", self.cli("list", error=True))
        self.assertFalse(self.index.parent.exists())
        self.cli("init")
        self.assertEqual("*", (self.index.parent / ".gitignore").read_text().strip())
        self.cli(*self.request)
        before = self.index.read_bytes()
        self.cli("init")
        self.assertIn("Review chat · α", self.cli("list", "ENGINEER"))
        self.assertEqual("No matching letters.", self.cli("list", "Reviewer"))
        self.assertEqual(before, self.index.read_bytes())

    def test_receipt_and_reply(self):
        self.cli("init")
        self.assertIn("Pending", self.cli(*self.request))
        self.cli("done", "Engineer", "MB-0001", "Too early", error=True)
        self.cli("ack", "Reviewer", "MB-0001", error=True)
        self.cli("missing", "Engineer", "MB-0001", "Need table")
        self.assertIn("Need table", self.cli("list"))
        self.cli("done", "Engineer", "MB-0001", "Still missing", error=True)
        self.assertIn("Acknowledged", self.cli("ack", "engineer", "mb-0001"))
        self.cli(*self.request, "--reply", "MB-0001", error=True)
        reply = ("post", "Engineer", "Reviewer", "Check result", "Test chat", "--reply")
        self.cli(*reply, "MB-9999", error=True)
        self.assertIn("MB-0002", self.cli(*reply, "mb-0001"))
        self.cli("done", "Engineer", "MB-0001", "Verified in MB-0002")
        self.cli("ack", "Engineer", "MB-0001", error=True)
        self.assertEqual("No matching letters.", self.cli("list", "Engineer"))
        self.assertIn("MB-0001 | Pending", self.cli("list", "Reviewer"))
        self.cli("ack", "Reviewer", "MB-0002")
        self.cli("done", "Reviewer", "MB-0002", "Reviewed")
        self.assertEqual("No matching letters.", self.cli("list"))
        self.assertEqual(2, self.cli("list", "--all").count("Completed"))

    def test_invalid_input_and_damaged_index(self):
        self.cli("init")
        self.cli(*self.request)
        before = self.index.read_bytes()
        for value in ("", " ", "line\nbreak", "a|b", "x" * 161):
            self.cli(*self.request[:-1], value, error=True)
        self.assertEqual(before, self.index.read_bytes())
        for damaged in (b"", before.replace(b"MB-0001", b"MB-0002"),
                        before.replace(b"Pending", b"Unknown"), before + b"| partial"):
            self.index.write_bytes(damaged)
            self.cli("init", error=True)
            self.cli(*self.request, error=True)
            self.assertEqual(damaged, self.index.read_bytes())

    @unittest.skipUnless(sys.platform == "win32", "Windows open file replacement")
    def test_blocked_replacement_preserves_register(self):
        self.cli("init")
        self.cli(*self.request)
        before = self.index.read_bytes()
        with self.index.open("rb"):
            self.cli("ack", "Engineer", "MB-0001", error=True)
        self.assertEqual(before, self.index.read_bytes())
        self.assertFalse(list(self.index.parent.glob("*.tmp")))
        self.assertIn("Acknowledged", self.cli("ack", "Engineer", "MB-0001"))

    def test_concurrent_posts_and_retries(self):
        self.cli("init")
        requests = [(*self.request[:-1], f"Chat {i}") for i in range(8)]
        retries = [("post", "REVIEWER", "engineer", *self.request[3:]), self.request] * 4
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(lambda args: self.cli(*args), requests + retries))
        self.assertEqual(1, len(set(results[8:])))
        rows = self.cli("list").splitlines()
        self.assertEqual(9, len(rows))
        for i in range(8):
            self.assertTrue(any(f"Chat {i} |" in row for row in rows))


if __name__ == "__main__":
    unittest.main()
