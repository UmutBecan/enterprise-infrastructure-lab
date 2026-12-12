"""Tests for tools/backup_preflight.py."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import backup_preflight as p

GIB = p.GIB


class Rule(unittest.TestCase):
    def test_required_is_archive_times_factor_plus_reserve(self):
        self.assertEqual(p.required_bytes(10 * GIB, 1.3, 2 * GIB), int(10 * GIB * 1.3 + 2 * GIB))

    def test_enough_space_passes(self):
        ok, needed, missing = p.check(30 * GIB, 20 * GIB, 1.3, 2 * GIB)
        self.assertTrue(ok)
        self.assertEqual(missing, 0)

    def test_the_incident_case_fails(self):
        # 18 GiB free, last archive 18.8 GiB: the job cannot finish, so it must not start.
        ok, needed, missing = p.check(18 * GIB, 18.8 * GIB)
        self.assertFalse(ok)
        self.assertGreater(missing, 0)

    def test_exact_boundary_passes(self):
        needed = p.required_bytes(10 * GIB)
        self.assertTrue(p.check(needed, 10 * GIB)[0])
        self.assertFalse(p.check(needed - 1, 10 * GIB)[0])

    def test_bad_input_is_rejected(self):
        with self.assertRaises(ValueError):
            p.required_bytes(-1)
        with self.assertRaises(ValueError):
            p.required_bytes(1, factor=0.5)


class Cli(unittest.TestCase):
    def run_cli(self, free_gib, last_gib, extra=()):
        lines = []
        code = p.main(["--path", "x", "--last-archive-gb", str(last_gib), *extra],
                      out=lines.append, free_fn=lambda _: int(free_gib * GIB))
        return code, "\n".join(lines)

    def test_exit_codes(self):
        self.assertEqual(self.run_cli(100, 20)[0], 0)
        code, text = self.run_cli(18, 18.8)
        self.assertEqual(code, 1)
        self.assertIn("do not start the job", text)

    def test_unreadable_path_is_exit_2(self):
        def boom(_):
            raise OSError("no such path")
        lines = []
        self.assertEqual(p.main(["--path", "x", "--last-archive-gb", "1"], out=lines.append, free_fn=boom), 2)


if __name__ == "__main__":
    unittest.main()
