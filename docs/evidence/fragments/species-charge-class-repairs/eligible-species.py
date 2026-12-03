#!/usr/bin/env python3
"""Measure which subject/charge-class pairs a tree accepts.

A subject is eligible for a class when ``<subject>_<class>_density`` parses
strictly with that subject and that class as its charge class and round-trips.
The script scans every subject in the tree's own vocabulary and prints the
eligible set, so the same instrument measures the base arm and the head arm.
Expectations are asserted: a mismatch prints ``FAILED`` and exits 1.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _classify(parse, parse_standard_name, name):
    try:
        parse(name, strict=True)
    except Exception as error:  # noqa: BLE001 - the oracle refuses in several types
        return False, f"refused ({type(error).__name__})"
    try:
        model = parse_standard_name(name)
    except Exception as error:  # noqa: BLE001
        return False, f"not flat-projectable ({type(error).__name__})"
    return True, model


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--arm", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--tree", required=True)
    parser.add_argument(
        "--expect-parse",
        action="append",
        default=[],
        metavar="NAME:SUBJECT:CHARGE_CLASS",
        help="assert NAME parses with parts NAME:SUBJECT:CHARGE_CLASS",
    )
    parser.add_argument(
        "--expect-plain",
        action="append",
        default=[],
        metavar="NAME:SUBJECT",
        help="assert NAME parses with SUBJECT and no charge class",
    )
    parser.add_argument("--expect-refuse", action="append", default=[], metavar="NAME")
    parser.add_argument("--dump-record", action="append", default=[], metavar="SUBJECT")
    args = parser.parse_args(argv)

    import imas_standard_names  # noqa: PLC0415
    from imas_standard_names.grammar import parse  # noqa: PLC0415
    from imas_standard_names.grammar.model import (  # noqa: PLC0415
        compose_standard_name,
        parse_standard_name,
    )
    from imas_standard_names.grammar.vocab_loaders import (  # noqa: PLC0415
        load_charge_classes,
        load_subjects,
    )

    failures: list[str] = []

    print(f"## arm {args.arm}")
    print(f"# revision: {args.revision}")
    print(f"# tree: {Path(args.tree).resolve()}")
    print(f"# module: {Path(imas_standard_names.__file__).resolve()}")
    print(f"# cwd: {Path.cwd().resolve()}")
    print(f"# command: {' '.join(sys.argv)}")

    subjects = sorted(load_subjects())
    classes = sorted(load_charge_classes())
    print(f"# subjects: {len(subjects)}")
    print(f"# charge classes: {classes}")

    eligible: list[str] = []
    for subject in subjects:
        for charge_class in classes:
            name = f"{subject}_{charge_class}_density"
            ok, detail = _classify(parse, parse_standard_name, name)
            if not ok:
                continue
            model = detail
            parts_match = (
                model.subject is not None
                and model.subject.value == subject
                and model.charge_class is not None
                and model.charge_class.value == charge_class
                and compose_standard_name(model) == name
            )
            if parts_match:
                eligible.append(f"{subject}:{charge_class}")

    print(f"ELIGIBLE_SET_JSON: {json.dumps(eligible)}")
    print("ELIGIBLE_SET:")
    for pair in eligible:
        print(f"  {pair}")
    print(f"# eligible pairs: {len(eligible)}")

    try:
        from imas_standard_names.grammar.vocab_loaders import (  # noqa: PLC0415
            load_subject_entries,
        )

        entries = load_subject_entries()
    except Exception as error:  # noqa: BLE001
        entries = None
        print(f"# per-subject record: unavailable ({type(error).__name__}: {error})")
    if entries is not None:
        print(f"# per-subject record: {len(entries)} entries")
        for subject in args.dump_record:
            entry = entries[subject]
            note = " ".join((entry.note or "").split())
            print(
                f"RECORD {subject}: charge_classes={entry.charge_classes} "
                f"ion_like={entry.ion_like} note={note!r}"
            )

    for spec in args.expect_parse:
        try:
            name, subject, charge_class = spec.split(":")
        except ValueError:
            failures.append(f"bad --expect-parse {spec!r}")
            continue
        ok, detail = _classify(parse, parse_standard_name, name)
        if not ok:
            failures.append(f"{name}: expected to parse, {detail}")
            continue
        model = detail
        got = (
            model.subject.value if model.subject is not None else None,
            model.charge_class.value if model.charge_class is not None else None,
        )
        round_trips = compose_standard_name(model) == name
        print(
            f"PROBE {name}: parsed subject={got[0]} charge_class={got[1]} "
            f"round_trips={round_trips}"
        )
        if got != (subject, charge_class) or not round_trips:
            failures.append(
                f"{name}: expected subject={subject} charge_class={charge_class} "
                f"round_trips=True, got subject={got[0]} charge_class={got[1]} "
                f"round_trips={round_trips}"
            )

    for spec in args.expect_plain:
        try:
            name, subject = spec.split(":")
        except ValueError:
            failures.append(f"bad --expect-plain {spec!r}")
            continue
        ok, detail = _classify(parse, parse_standard_name, name)
        if not ok:
            failures.append(f"{name}: expected to parse, {detail}")
            continue
        model = detail
        got_subject = model.subject.value if model.subject is not None else None
        got_class = model.charge_class.value if model.charge_class is not None else None
        round_trips = compose_standard_name(model) == name
        print(
            f"PROBE {name}: parsed subject={got_subject} "
            f"charge_class={got_class} round_trips={round_trips}"
        )
        if got_subject != subject or got_class is not None or not round_trips:
            failures.append(
                f"{name}: expected subject={subject} with no charge class and "
                f"round_trips=True, got subject={got_subject} "
                f"charge_class={got_class} round_trips={round_trips}"
            )

    for name in args.expect_refuse:
        ok, detail = _classify(parse, parse_standard_name, name)
        print(f"PROBE {name}: {'parsed' if ok else detail}")
        if ok:
            failures.append(f"{name}: expected refusal, parsed")

    if failures:
        for failure in failures:
            print(f"FAILED {failure}")
        return 1
    print("ALL EXPECTATIONS MET")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
