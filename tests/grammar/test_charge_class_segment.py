"""The charge-class grammar segment: ion/neutral after a species subject.

A species name may state whether it counts the ions of that species (summed
over every positive charge state, neutrals excluded) or its neutral particles
(atoms and molecules, ions excluded). The charge class is a separate part of
the parse, rendered immediately after the subject and before any state
refinement: ``<population>_<subject>_<charge_class>_<state>_<base>``. It is not
a compound subject token — the subject stays the species — so the charge-class
variants of one species group together under it.
"""

from __future__ import annotations

import pytest

from imas_standard_names.grammar import parse
from imas_standard_names.grammar.model import (
    compose_standard_name,
    parse_standard_name,
)
from imas_standard_names.grammar.model_types import ChargeClass, Subject
from imas_standard_names.grammar.parser import ParseError
from imas_standard_names.grammar.vocab_loaders import load_charge_classes

# The subject vocabulary as it stood before the charge-class segment was added.
# The charge class reuses the existing ion/neutral subject words rather than
# introducing new subject tokens, so this set must not grow.
_BASE_SUBJECTS: frozenset[str] = frozenset(
    {
        "alpha_particle",
        "ammonia",
        "ammonia_deuterated",
        "argon",
        "beryllium",
        "boron",
        "carbon",
        "deuterated_methane",
        "deuterium",
        "deuterium_deuterium",
        "deuterium_tritium",
        "edge_localized_mode",
        "electron",
        "ethane",
        "ethylene",
        "gyrokinetic",
        "gyrocenter",
        "halo",
        "hard_xray",
        "helium",
        "helium_3",
        "helium_4",
        "hydrogen",
        "hydrogenic",
        "impurity_ion",
        "impurity_species",
        "ion",
        "ion_charge_state",
        "ion_species",
        "ion_state",
        "iron",
        "krypton",
        "lithium",
        "lithium_6",
        "methane",
        "methane_carbon_13",
        "neon",
        "neutral",
        "neutral_beam",
        "neutral_species",
        "neutral_state",
        "neutron",
        "nitrogen",
        "oxygen",
        "pellet",
        "pellet_species",
        "pfirsch_schlueter",
        "propane",
        "runaway_electron",
        "shattered_pellet",
        "shattered_pellet_fragment",
        "shattered_pellet_species",
        "silane",
        "state",
        "tritium",
        "tritium_tritium",
        "tungsten",
        "xenon",
    }
)

_CHARGE_CLASS_NAMES = [
    # name, subject, charge_class
    ("beryllium_ion_density", "beryllium", "ion"),
    ("deuterium_neutral_density", "deuterium", "neutral"),
    ("nitrogen_ion_density_at_divertor_target", "nitrogen", "ion"),
    ("toroidal_beryllium_ion_velocity_at_pedestal_top", "beryllium", "ion"),
    ("line_averaged_xenon_ion_density", "xenon", "ion"),
    ("tungsten_ion_temperature", "tungsten", "ion"),
    ("helium_3_neutral_density", "helium_3", "neutral"),
]


@pytest.mark.parametrize(("name", "subject", "charge_class"), _CHARGE_CLASS_NAMES)
def test_charge_class_parses_round_trips_and_names_both_parts(
    name: str, subject: str, charge_class: str
) -> None:
    parse(name, strict=True)
    model = parse_standard_name(name)
    assert model.subject.value == subject, f"{name}: subject"
    assert model.charge_class is not None, f"{name}: charge_class absent"
    assert model.charge_class.value == charge_class, f"{name}: charge_class"
    assert compose_standard_name(model) == name


@pytest.mark.parametrize(("name", "subject", "charge_class"), _CHARGE_CLASS_NAMES)
def test_charge_class_is_a_separate_part_not_a_subject_token(
    name: str, subject: str, charge_class: str
) -> None:
    ir = parse(name, strict=True).ir
    tokens = [qualifier.token for qualifier in ir.qualifiers]
    assert subject in tokens
    index = tokens.index(subject)
    assert charge_class in tokens[index + 1 :], (
        f"{name}: charge class not after subject"
    )
    assert f"{subject}_{charge_class}" not in tokens, (
        "charge class fused into a subject"
    )


@pytest.mark.parametrize(
    ("name", "subject"),
    [
        ("beryllium_density", "beryllium"),
        ("nitrogen_density_at_divertor_target", "nitrogen"),
        ("ion_density", "ion"),
        ("neutral_density", "neutral"),
        ("alpha_particle_density", "alpha_particle"),
        ("deuterium_tritium_density", "deuterium_tritium"),
        ("hydrogenic_density", "hydrogenic"),
        ("electron_density", "electron"),
    ],
)
def test_bare_species_keeps_parsing_without_a_charge_class(
    name: str, subject: str
) -> None:
    model = parse_standard_name(name)
    assert model.subject.value == subject, f"{name}: subject"
    assert model.charge_class is None, f"{name}: unexpected charge class"
    assert compose_standard_name(model) == name


@pytest.mark.parametrize(
    "name",
    [
        "alpha_particle_ion_density",
        "ion_neutral_density",
        "electron_ion_density",
        "beryllium_tungsten_density",
    ],
)
def test_ineligible_subject_charge_class_is_refused(name: str) -> None:
    with pytest.raises(ParseError):
        parse(name, strict=True)


def test_subject_vocabulary_is_unchanged() -> None:
    # No subject token is added to carry a charge class; the base set stands.
    assert frozenset(s.value for s in Subject) == _BASE_SUBJECTS


def test_two_charge_classes_are_pinned() -> None:
    # The contract: exactly two charge classes, and the vocabulary file drives
    # them. Removing either from charge_classes.yml makes the loaded set
    # disagree with the generated enum and fails here.
    expected = frozenset({"ion", "neutral"})
    assert frozenset(c.value for c in ChargeClass) == expected
    assert load_charge_classes() == expected
