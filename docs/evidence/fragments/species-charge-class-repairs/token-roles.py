#!/usr/bin/env python3
"""Measure how a species token's role is read, one tree at a time.

Two readings share one rule: a token's role follows from its place. A token
directly after a species that may take a charge class is a charge class; a
token standing alone as an operand is a subject. This instrument measures a
single arm (a revision and its tree) and can compare two arms' readings.

Per arm it asserts an expectation table, records every named spelling's parts,
and reads a reference population of names to compare acceptance and parts
across arms. Mismatches print ``FAILED`` and exit 1.

Usage:
  token-roles.py arm --arm base --revision v0.12.0rc2 --tree DIR \
      --expect BASE.json --names NAMES.txt --json-out BASE.out.json
  token-roles.py compare --left BASE.out.json --right HEAD.out.json \
      --names NAMES.txt
"""

import argparse
import json
import sys
from pathlib import Path

# Names whose reading this node is allowed to change: the restored ratio
# operand, and the deuterium-tritium fuel mix stating its charge class.
ALLOWED_DIFFS = frozenset(
    {
        "ratio_of_ion_to_electron_density",
        "deuterium_tritium_ion_density",
        "deuterium_tritium_ion_density_at_limiter",
        "toroidal_deuterium_tritium_ion_velocity_at_plasma_boundary",
        "deuterium_tritium_neutral_density",
    }
)

REACTION_CHANNEL = "reaction_channel"


def _reading(parse, compose_ir, parse_standard_name, reaction_tokens, name):
    """Return a comparable reading of one name in the tree under test."""
    try:
        result = parse(name, strict=True)
    except Exception as error:  # noqa: BLE001 - the oracle refuses in several types
        return {"status": "refused", "error": type(error).__name__}
    try:
        rendered = compose_ir(result.ir)
    except Exception as error:  # noqa: BLE001
        return {"status": "uncomposable", "error": type(error).__name__}
    try:
        model = parse_standard_name(name)
    except Exception as error:  # noqa: BLE001
        return {"status": "not-flat-projectable", "error": type(error).__name__}
    parts = model.model_dump(exclude_none=True, mode="json")
    model_qualifiers = [str(token) for token in parts.get("qualifier", [])]
    return {
        "status": "accepted",
        "round_trips": rendered == name,
        "parts": parts,
        "reaction_channel_qualifier": any(
            token in reaction_tokens for token in model_qualifiers
        ),
    }


def _check(expectation, name, reading, failures):
    """Assert one expectation entry against the measured reading."""
    want = expectation.get("status")
    if want and reading["status"] != want:
        failures.append(f"{name}: status {reading['status']!r} != {want!r} {reading}")
        return
    if want != "accepted":
        return
    if not reading["round_trips"]:
        failures.append(f"{name}: strict parse does not round-trip")
    for key, expected in expectation.get("parts", {}).items():
        actual = reading["parts"].get(key)
        if actual != expected:
            failures.append(f"{name}: part {key}={actual!r} != {expected!r}")
    if "reaction_channel_qualifier" in expectation:
        actual = bool(reading["reaction_channel_qualifier"])
        if actual != expectation["reaction_channel_qualifier"]:
            failures.append(
                f"{name}: reaction_channel_qualifier={actual} "
                f"!= {expectation['reaction_channel_qualifier']}"
            )


def run_arm(args) -> int:
    import imas_standard_names  # noqa: PLC0415
    from imas_standard_names.grammar import compose  # noqa: PLC0415
    from imas_standard_names.grammar.model import (  # noqa: PLC0415
        parse_standard_name,
    )
    from imas_standard_names.grammar.parser import parse  # noqa: PLC0415
    from imas_standard_names.grammar.vocab_loaders import (  # noqa: PLC0415
        load_qualifier_categories,
    )

    expectation = json.loads(Path(args.expect).read_text())
    names = [line.strip() for line in Path(args.names).read_text().splitlines()]
    reaction_tokens = frozenset(
        token
        for token, category in load_qualifier_categories().items()
        if category == REACTION_CHANNEL
    )

    print(f"## arm {args.arm}")
    print(f"# revision: {args.revision}")
    print(f"# tree: {Path(args.tree).resolve()}")
    print(f"# module: {Path(imas_standard_names.__file__).resolve()}")
    print(f"# cwd: {Path.cwd().resolve()}")
    print(f"# command: {' '.join(sys.argv)}")
    print(f"# reference names: {len(names)}")

    failures: list[str] = []
    readings: dict[str, dict] = {}
    print("## named checks")
    for name, entry in expectation.items():
        reading = _reading(parse, compose, parse_standard_name, reaction_tokens, name)
        readings[name] = reading
        _check(entry, name, reading, failures)
        status = reading["status"]
        print(f"{status:22s} {name}")
        if status == "accepted":
            parts = dict(reading["parts"])
            parts["reaction_channel_qualifier"] = reading["reaction_channel_qualifier"]
            print(f"    parts: {json.dumps(parts, sort_keys=True)}")
        else:
            print(f"    error: {reading['error']}")

    print("## reference population")
    for name in names:
        readings[name] = _reading(
            parse, compose, parse_standard_name, reaction_tokens, name
        )
    reference = [readings[name] for name in names]
    accepted = sum(1 for value in reference if value["status"] == "accepted")
    print(f"# names read: {len(reference)}")
    print(f"# names accepted: {accepted}")
    print(f"# names refused: {len(reference) - accepted}")

    Path(args.json_out).write_text(json.dumps(readings, sort_keys=True))

    if failures:
        for failure in failures:
            print(f"FAILED {failure}")
        print(f"# failures: {len(failures)}")
        return 1
    print("# failures: 0")
    return 0


def run_compare(args) -> int:
    left = json.loads(Path(args.left).read_text())
    right = json.loads(Path(args.right).read_text())
    names = [line.strip() for line in Path(args.names).read_text().splitlines()]

    print("## arms compared")
    print(f"# left: {args.left}")
    print(f"# right: {args.right}")
    for label, arm in (("left", left), ("right", right)):
        accepted = sum(
            1 for name in names if arm.get(name, {}).get("status") == "accepted"
        )
        print(f"# {label} accepted: {accepted} of {len(names)}")

    diffs = [
        name
        for name in names
        if (left.get(name), right.get(name))
        and _comparable(left.get(name)) != _comparable(right.get(name))
    ]
    print(f"# names differing: {len(diffs)}")
    for name in diffs:
        print(f"{name}")
        print(f"    left : {json.dumps(_comparable(left.get(name)), sort_keys=True)}")
        print(f"    right: {json.dumps(_comparable(right.get(name)), sort_keys=True)}")

    unexpected = sorted(set(diffs) - ALLOWED_DIFFS)
    if unexpected:
        for name in unexpected:
            print(f"FAILED unexpected reading change: {name}")
        return 1
    if args.expect_diffs is not None and len(diffs) != args.expect_diffs:
        print(f"FAILED differing names {len(diffs)} != {args.expect_diffs}")
        return 1
    print("# failures: 0")
    return 0


def _comparable(reading):
    if reading is None:
        return {"status": "absent"}
    return reading


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    arm = sub.add_parser("arm")
    arm.add_argument("--arm", required=True)
    arm.add_argument("--revision", required=True)
    arm.add_argument("--tree", required=True)
    arm.add_argument("--expect", required=True)
    arm.add_argument("--names", required=True)
    arm.add_argument("--json-out", required=True)

    compare = sub.add_parser("compare")
    compare.add_argument("--left", required=True)
    compare.add_argument("--right", required=True)
    compare.add_argument("--names", required=True)
    compare.add_argument(
        "--expect-diffs",
        type=int,
        default=None,
        help="assert exactly this many names differ (a positive control)",
    )

    args = parser.parse_args(argv)
    if args.command == "arm":
        return run_arm(args)
    return run_compare(args)


if __name__ == "__main__":
    raise SystemExit(main())
