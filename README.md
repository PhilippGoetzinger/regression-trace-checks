# Regression trace checks

[Release 1.0.0](https://github.com/PhilippGoetzinger/regression-trace-checks/releases/tag/v1.0.0) · [Software DOI · 10.5281/zenodo.25833673](https://doi.org/10.5281/zenodo.25833673)

A warning appears twice on the console. After a fix, it appears once. Did the recorder still receive it?

This small Python checker tests a specific promise about an edit. Choose the occurrence to delete in advance, then check the remaining events, their arguments, their order and any setup values you care about.

**[Try the interactive example](https://philippgoetzinger.github.io/regression-trace-checks/)** · [Python module](regression_trace_checks.py) · [Research archive](https://doi.org/10.5281/zenodo.25670888)

## One log line, two destinations

The original trace is `console → recorder → console`. The intended change removes the **last** console call.

| Proposed trace | One console call | Exact sequence |
| --- | --- | --- |
| `console` | Pass | Fail. The recorder disappeared. |
| `recorder → console` | Pass | Fail. The order changed. |
| `console → recorder` | Pass | Pass. Both calls remain in order. |

Download [the standalone HTML demo](https://raw.githubusercontent.com/PhilippGoetzinger/regression-trace-checks/main/docs/index.html) and open it locally. Try each edit, change the starting log level and export a test case by copying its JSON. The demo works offline.

## Run the examples

Use Python 3.10 or later. The checker uses only the standard library. Run these commands from the repository root.

```sh
python3 -m unittest -v
python3 regression_trace_checks.py examples/preserved.json
```

The following example deliberately fails the sequence check and exits with status 1.

```sh
python3 regression_trace_checks.py examples/missing-recorder.json
```

The command accepts a JSON file or `-` for standard input. Supply `original` and `candidate` as arrays and `remove` as a zero-based index into the original. Include both `setup` and `new_setup` to compare initial conditions. Exit codes are 0 for a match, 1 for a mismatch and 2 for invalid input.

## Use it in a test

Copy [regression_trace_checks.py](regression_trace_checks.py) into your project or import it from the repository root.

```python
from regression_trace_checks import check_duplicate

result = check_duplicate(
    original=["console", "recorder", "console"],
    remove=2,
    candidate=["console"],
    setup="INFO",
    new_setup="INFO",
)

assert result["count"]
assert not result["order"]
assert not result["preserve"]
```

The count rule requires exactly one fewer occurrence of the designated event. If three copies were present, two should remain. Events can include arguments such as `{"op": "send", "destination": "recorder"}`. Equality follows Python's `==`. Choose a consistent representation for your traces.

- `count` checks the frequency of the designated event.
- `order` checks the entire candidate against the original with that one occurrence deleted.
- `count_order` requires both checks to pass.
- `setup` compares the supplied setup values. If you omit both, it passes automatically.
- `preserve` requires every check to pass.

For a separate count observation, call `compare(original, remove, candidate, count_ok, *, setup=None, new_setup=None)` with a Boolean `count_ok`. This lower-level function accepts any valid deletion position, including a unique event.

## What a match tells you

The check covers only the observations you supplied. A logging route can match while a destination silently discards a message. Assert actual delivery separately. Conversely, a harmless reorder can fail an exact sequence test. Use this check when preserving order is part of the requirement.

## Source and attribution

Philipp Goetzinger · [CC BY 4.0](LICENSE.md) · [Citation metadata](CITATION.cff)

The unchanged `compare` function comes from `Replication.zip → S2/compare.py` inside [version 2 of the Zenodo replication archive](https://doi.org/10.5281/zenodo.25670888). This standalone extract adds a duplicate count rule, a command line interface, tests and a constructed logging example. The full WordPress, Flask and CMake studies are available in the archive.
