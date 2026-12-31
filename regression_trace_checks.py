"""Check a trace against one preselected deletion and optional setup values.

The compare function is excerpted verbatim from Philipp Goetzinger's
S2/compare.py, https://doi.org/10.5281/zenodo.25670888 (CC BY 4.0).
The input checks, duplicate count rule and command line interface are new.
"""

import argparse
import json
from pathlib import Path
import sys


def compare(original, remove, candidate, count_ok, *, setup=None, new_setup=None):
    """Match one specified deletion, preserving arguments, order and selected setup.

    The caller must justify the position. Never pick it by looking at the candidate.
    With no setup observation both setup arguments are None. Then the last stage
    contributes nothing. Agreement does not imply equality of unrestricted behavior.
    """
    if not 0 <= remove < len(original):
        raise IndexError("designate one occurrence in the original")
    expected = original[:remove] + original[remove + 1:]
    order = candidate == expected
    return dict(count=bool(count_ok), order=order, count_order=count_ok and order,
                setup=setup == new_setup, preserve=count_ok and order and setup == new_setup)


def check_duplicate(original, remove, candidate, *, setup=None, new_setup=None):
    """Require one fewer occurrence of a repeated event, preserving the rest.

    Use two lists of comparable events and the zero-based index of the
    occurrence intended for deletion. Equality follows Python's == operator.
    For a different count rule, call compare() with a Boolean count_ok.
    """
    if not isinstance(original, list) or not isinstance(candidate, list):
        raise TypeError("original and candidate must be lists")
    if type(remove) is not int:
        raise TypeError("remove must be an integer index")
    if not 0 <= remove < len(original):
        raise IndexError("remove is outside the original trace")
    event = original[remove]
    before = original.count(event)
    if before < 2:
        raise ValueError("the designated event must occur at least twice")
    return compare(original, remove, candidate, candidate.count(event) == before - 1,
                   setup=setup, new_setup=new_setup)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check one duplicate removal in a JSON trace.")
    parser.add_argument("trace", help="JSON file or - for standard input")
    args = parser.parse_args(argv)
    try:
        text = sys.stdin.read() if args.trace == "-" else Path(args.trace).read_text(encoding="utf-8")
        case = json.loads(text)
        if not isinstance(case, dict):
            raise ValueError("expected a JSON object")
        if ("setup" in case) != ("new_setup" in case):
            raise ValueError("provide both setup and new_setup, or omit both")
        result = check_duplicate(**case)
    except (ValueError, TypeError, IndexError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["preserve"] else 1


if __name__ == "__main__":
    sys.exit(main())
