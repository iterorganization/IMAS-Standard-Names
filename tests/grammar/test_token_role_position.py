"""A species token's role follows from its place in the name.

A token directly after a species that may take a charge class is that species'
charge class; a token standing alone as an operand is a subject. The rule reads
both a restored ratio operand and the fuel mix stating its charge class:

- ``ratio_of_ion_to_electron_density`` has two operands, each with base
  ``density``; the first operand's base is elided before ``to``, so its only
  spelled token is the subject ``ion``.
- ``deuterium_tritium_ion_density`` is the fuel mix with charge class ``ion``,
  not a ``deuterium_tritium`` reaction-channel qualifier on the subject ``ion``.

The pair still scopes a following product species, so
``deuterium_tritium_neutron_flux`` keeps its reaction-channel reading.
"""

from __future__ import annotations

import pytest

from imas_standard_names.grammar import compose, parse
from imas_standard_names.grammar.model import parse_standard_name
from imas_standard_names.grammar.parser import ParseError, load_default_vocabularies
from imas_standard_names.grammar.vocab_loaders import load_qualifier_categories

REACTION_CHANNEL_TOKENS = frozenset(
    token
    for token, category in load_qualifier_categories().items()
    if category == "reaction_channel"
)


def _round_trips(name: str) -> bool:
    return compose(parse(name, strict=True).ir) == name


def test_ion_is_a_subject_when_it_stands_alone_as_an_operand() -> None:
    name = "ratio_of_ion_to_electron_density"

    assert _round_trips(name)
    model = parse_standard_name(name)
    assert model.binary_operator.value == "ratio_of"
    assert model.physical_base == "ion"
    assert model.secondary_base == "electron_density"
    # The elided base is the sibling's density: restored, the operand reads as
    # subject ion over ``density``.
    ion = parse_standard_name("ion_density")
    assert ion.subject.value == "ion"
    assert ion.physical_base == "density"
    assert ion.charge_class is None
    electron = parse_standard_name("electron_density")
    assert electron.subject.value == "electron"
    assert electron.physical_base == "density"
    # ``ion`` is not a registered base: the operand is accepted only as an
    # elided qualifier, never as a literal base token.
    assert "ion" not in load_default_vocabularies().bases


@pytest.mark.parametrize(
    "name",
    [
        "deuterium_tritium_ion_density",
        "deuterium_tritium_ion_density_at_limiter",
        "toroidal_deuterium_tritium_ion_velocity_at_plasma_boundary",
    ],
)
def test_fuel_mix_states_its_ion_class(name: str) -> None:
    assert _round_trips(name)
    model = parse_standard_name(name)
    assert model.subject.value == "deuterium_tritium"
    assert model.charge_class.value == "ion"
    assert not REACTION_CHANNEL_TOKENS & {token.value for token in model.qualifier}


def test_fuel_mix_refuses_the_class_its_record_does_not_list() -> None:
    with pytest.raises(ParseError, match="charge class 'neutral' is not valid"):
        parse("deuterium_tritium_neutral_density", strict=True)


def test_fuel_mix_without_a_charge_class_keeps_its_species_reading() -> None:
    assert _round_trips("deuterium_tritium_density")
    model = parse_standard_name("deuterium_tritium_density")
    assert model.subject.value == "deuterium_tritium"
    assert model.charge_class is None
    assert not model.qualifier


def test_reaction_pair_still_scopes_a_following_product_species() -> None:
    assert _round_trips("deuterium_tritium_neutron_flux")
    model = parse_standard_name("deuterium_tritium_neutron_flux")
    assert model.subject.value == "neutron"
    assert "deuterium_tritium" in {token.value for token in model.qualifier}
