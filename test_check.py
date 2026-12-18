import json
import io
import os
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

import run_examples
from pathlib import Path
import subprocess
import sys
import unittest

from check import check, key, statements


def cli(*args):
    return subprocess.run([sys.executable, str(Path(__file__).with_name("check.py")),
                           "--", *args], encoding="utf-8", capture_output=True)


class Mechanics(unittest.TestCase):
    def test_abbreviation_boundary(self):
        for token in ("e.g.", "I.E.", "Mr.", "Ms.", "Mrs.", "Dr.", "Prof."):
            with self.subTest(token=token):
                phrase = f"x {token} Y."
                self.assertEqual(statements(phrase + " Z."), [phrase, "Z."])
                self.assertEqual(check(phrase, "Y.")[0]["verdict"], "unsupported")

    def test_boundaries(self):
        self.assertEqual(statements("• x. y;z\n- 1.2"), ["x.", "y;z\n1.2"])

    def test_normalization(self):
        self.assertEqual(key("X   Y."), "X Y")

    def test_distinctions(self):
        for token in ("-1", "+1", "1%", "1.1", "<1"):
            self.assertNotEqual(key(token), key("1"))

    def test_scoped_list(self):
        for marker in ("-", "*", "•", "2.", "2)"):
            source = f"Only plan A allows:\n- X is enabled.\n{marker} Y is enabled."
            self.assertEqual(check(source, "Y is enabled.")[0]["verdict"], "unsupported")
            self.assertEqual(check(f"{marker} x.", "x.")[0]["verdict"], "unsupported")
        self.assertEqual(check("- x.\n\nz.", "z.")[0]["verdict"], "supported")

    def test_answer_numbering(self):
        rows = check("X. Y.", "1. X.\n  2. Y.")
        self.assertEqual([r["claim"] for r in rows], ["X.", "Y."])
        self.assertEqual(statements("1) X.\n2) 1.2"), ["X.", "1.2"])

    def test_quoted_question(self):
        for text in ('"X?"', "“X?”", "'X?'", "‘X?’"):
            self.assertEqual(check(text, text)[0]["verdict"], "unsupported")

    def test_conditions(self):
        bare = "y is allowed."
        for join in (",\n", "; ", ";\r\n"):
            restricted = "If x is zero" + join + bare
            with self.subTest(join=join):
                self.assertEqual(check(restricted, bare)[0]["verdict"], "unsupported")
                rows = check(bare, restricted)
                self.assertEqual([r["verdict"] for r in rows], ["unsupported"])
                self.assertEqual(rows[0]["claim"], restricted)
                full = check(restricted, restricted.replace("\n", " "))
                self.assertEqual(full[0]["evidence"], restricted)

    def test_units(self):
        self.assertEqual(check("1 mW", "1 MW")[0]["verdict"], "unsupported")

    @patch.dict(os.environ, {"PYTHONIOENCODING": "ascii"})
    def test_ascii(self):
        run = cli("₹", "₹1")
        self.assertEqual(run.returncode, 2)
        run = cli("₹1", "₹1")
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertTrue(run.stdout.isascii())
        self.assertEqual(json.loads(run.stdout)[0]["claim"], "₹1")

    def test_fixture_errors(self):
        for value, status in [("{", 2), ("[]", 2), ('{"supported":null}', 1)]:
            errors = io.StringIO()
            with patch.object(Path, "read_text", return_value=value):
                with redirect_stderr(errors), redirect_stdout(io.StringIO()):
                    self.assertEqual(run_examples.main(), status)
            self.assertTrue(errors.getvalue().strip())

    def test_type(self):
        with self.assertRaises(ValueError):
            statements(None)

    def test_cli_validation(self):
        for inputs in [("", "_"), ("x", "  ")]:
            self.assertEqual(cli(*inputs).returncode, 2)

    def test_cli_json(self):
        result = cli("α", "α")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout),
                         [dict(claim="α", verdict="supported", evidence="α")])


if __name__ == "__main__":
    unittest.main()
