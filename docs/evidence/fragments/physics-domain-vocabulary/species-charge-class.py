"""Deterministic evidence battery for the species charge class.

Each arm imports the grammar from whatever tree PYTHONPATH points at and prints
one sorted line per measurement, so ``diff`` of the two arms is the evidence.
Corpus names come from the base tree in both arms, so the input set is identical.

    PYTHONPATH=<base-tree> python species-charge-class.py --arm base \\
        --corpus-tree <base-tree> --live <live.json>
    PYTHONPATH=<head-tree> python species-charge-class.py --arm head \\
        --corpus-tree <base-tree> --live <live.json>
"""

import argparse
import hashlib
import json
import pathlib
import re

import imas_standard_names.grammar.parser
from imas_standard_names.grammar import compose, parse
from imas_standard_names.grammar.model import (
    compose_standard_name,
    parse_standard_name,
)
from imas_standard_names.grammar.model_types import Subject

RULED = [
    ("beryllium_ion_density", "beryllium", "ion"),
    ("deuterium_neutral_density", "deuterium", "neutral"),
    ("nitrogen_ion_density_at_divertor_target", "nitrogen", "ion"),
    ("toroidal_beryllium_ion_velocity_at_pedestal_top", "beryllium", "ion"),
    ("line_averaged_xenon_ion_density", "xenon", "ion"),
    ("tungsten_ion_temperature", "tungsten", "ion"),
    ("helium_3_neutral_density", "helium_3", "neutral"),
]

BARE = [
    "beryllium_density",
    "nitrogen_density_at_divertor_target",
    "toroidal_beryllium_velocity_at_pedestal_top",
    "ion_density",
    "neutral_density",
    "electron_density",
    "alpha_particle_density",
    "deuterium_tritium_density",
    "hydrogenic_density",
    "helium_3_density",
    "tungsten_temperature",
]

_TOKEN = re.compile(r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b")
CORPUS_REL = (
    "tests/grammar",
    "docs/grammar-reference.md",
    "imas_standard_names/grammar/vocabularies/subjects.yml",
)


def _norm(name):
    return re.sub(r"_+", "_", name.casefold()).strip("_")


def _parts(name):
    try:
        ir = parse(name, strict=True).ir
    except Exception as exc:  # noqa: BLE001 - refusal is a measurement
        return f"REFUSED:{type(exc).__name__}"
    try:
        model = parse_standard_name(name)
    except ValueError:
        return "subject=- charge=- base=- rt=FLAT_UNREPRESENTABLE ir_ok=True"
    subject = model.subject.value if model.subject is not None else "-"
    cc = getattr(model, "charge_class", None)
    cc = cc.value if cc is not None else "-"
    base = model.physical_base or model.geometric_base or "-"
    rt = compose_standard_name(model) == name and compose(ir) == name
    return f"subject={subject} charge={cc} base={base} rt={rt}"


def _corpus(tree):
    root = pathlib.Path(tree)
    names = set()
    for rel in CORPUS_REL:
        target = root / rel
        files = (
            sorted(p for p in target.rglob("*") if p.suffix in {".py", ".md", ".yml"})
            if target.is_dir()
            else [target]
        )
        for f in files:
            if f.is_file():
                names |= set(_TOKEN.findall(f.read_text(errors="ignore")))
    return names


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True)
    ap.add_argument("--corpus-tree", required=True)
    ap.add_argument("--live", default=None)
    a = ap.parse_args(argv)

    print(f"# arm={a.arm}")
    print(f"# module={imas_standard_names.grammar.parser.__file__}")

    for name, _s, _c in RULED:
        print(f"RULED {name} {_parts(name)}")
    for name in BARE:
        print(f"BARE {name} {_parts(name)}")
    for name in sorted(_corpus(a.corpus_tree)):
        print(f"CORPUS {name} {_parts(name)}")

    vocab = sorted(s.value for s in Subject)
    print(f"SUBJECT_COUNT {len(vocab)}")
    for t in vocab:
        print(f"SUBJECT {t}")

    if a.live:
        with open(a.live) as fh:
            data = json.load(fh)
        names = data["names"] if isinstance(data, dict) else data
        keys = {_norm(n) for n in names}
        digest = hashlib.sha256("\n".join(sorted(names)).encode()).hexdigest()[:16]
        print(f"LIVE_COUNT {len(names)}")
        print(f"LIVE_DIGEST {digest}")
        for name, _s, _c in RULED:
            print(f"COLLISION {name} {'present' if _norm(name) in keys else 'absent'}")


if __name__ == "__main__":
    main()
