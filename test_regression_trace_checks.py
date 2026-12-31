"""Contract checks and executable examples for the standalone checker."""

import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest

from regression_trace_checks import check_duplicate, compare

ROOT = Path(__file__).parent


class TestDuplicate(unittest.TestCase):
    def test_count_can_hide_a_lost_recorder(self):
        actual = check_duplicate(["console", "recorder", "console"], 2, ["console"])
        self.assertEqual(actual, dict(count=True, order=False, count_order=False,
                                      setup=True, preserve=False))

    def test_chosen_position_changes_the_answer(self):
        before = ["console", "recorder", "console"]
        after = ["recorder", "console"]
        self.assertFalse(check_duplicate(before, 2, after)["preserve"])
        self.assertTrue(check_duplicate(before, 0, after)["preserve"])

    def test_setup_is_independent_of_order(self):
        result = check_duplicate(["A", "B", "A"], 2, ["A", "B"], setup="INFO", new_setup="ERROR")
        self.assertTrue(result["count_order"])
        self.assertFalse(result["setup"])
        self.assertFalse(result["preserve"])

    def test_arguments_matter(self):
        before = [{"op": "log"}, {"op": "write", "key": "A"}, {"op": "log"}]
        after = [{"op": "log"}, {"op": "write", "key": "B"}]
        self.assertFalse(check_duplicate(before, 2, after)["preserve"])

    def test_three_occurrences_become_two(self):
        self.assertTrue(check_duplicate([1, 1, 1], 0, [1, 1])["preserve"])
        self.assertFalse(check_duplicate([1, 1, 1], 0, [1])["count"])

    def test_bad_inputs(self):
        for index in (-1, 2):
            with self.assertRaises(IndexError):
                check_duplicate(["A", "A"], index, ["A"])
        for index in (True, 1.0, "0"):
            with self.assertRaises(TypeError):
                check_duplicate(["A", "A"], index, ["A"])
        with self.assertRaises(ValueError):
            check_duplicate(["A", "B"], 1, ["A"])
        with self.assertRaises(TypeError):
            check_duplicate("AA", 1, ["A"])

    def test_custom_rule_can_veto_order(self):
        self.assertFalse(compare("ABA", 2, "AB", False)["preserve"])

    def test_short_traces(self):
        for size in range(2, 6):
            for trace in itertools.product("AB", repeat=size):
                for i, event in enumerate(trace):
                    if trace.count(event) < 2:
                        continue
                    expected = list(trace)
                    del expected[i]
                    for candidate in itertools.product("AB", repeat=size - 1):
                        result = check_duplicate(list(trace), i, list(candidate))
                        self.assertEqual(result["preserve"], list(candidate) == expected)


class TestCommand(unittest.TestCase):
    def run_check(self, filename="-", payload=""):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "regression_trace_checks.py"), filename],
            input=payload, text=True, capture_output=True,
        )

    def test_examples(self):
        for name, code in [("preserved", 0), ("missing-recorder", 1)]:
            proc = self.run_check(str(ROOT / "examples" / (name + ".json")))
            self.assertEqual(proc.returncode, code, proc.stderr)
            self.assertEqual(json.loads(proc.stdout)["preserve"], code == 0)

    def test_stdin(self):
        case = dict(original=["A", "A"], remove=1, candidate=["A"])
        self.assertEqual(self.run_check(payload=json.dumps(case)).returncode, 0)
        case["setup"] = "INFO"
        self.assertEqual(self.run_check(payload=json.dumps(case)).returncode, 2)

    def test_invalid_input(self):
        for invalid in ("[", "null", "{}"):
            self.assertEqual(self.run_check(payload=invalid).returncode, 2)


if __name__ == "__main__":
    unittest.main()
