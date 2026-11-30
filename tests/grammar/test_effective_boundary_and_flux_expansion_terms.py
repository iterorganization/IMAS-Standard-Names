"""The effective boundary, signed-q minimum and flux-expansion terms are governed.

Each of the three terms carries the meaning the grammar documents, and each
distinct semantics from the nearest registered term it must not be confused
with. The spellings the terms unblock parse strictly and round-trip.
"""

import pytest

from imas_standard_names import ParseError, compose, parse
from imas_standard_names.grammar.ir import LocusRelation, LocusType
from imas_standard_names.grammar.vocab_loaders import (
    load_locus_registry,
    load_physical_bases,
)

EFFECTIVE_PLASMA_BOUNDARY_DEFINITION = (
    "The plasma boundary a source selects for a quantity when it is not the "
    "last closed flux surface: the flux surface the source names as its "
    "plasma boundary, which may be a computational or fitted boundary rather "
    "than the outermost closed field line. The last closed flux surface "
    "itself is plasma_boundary, and remains a distinct locus."
)
SAFETY_FACTOR_MINIMUM_POSITION_DEFINITION = (
    "The surface on which the signed safety factor reaches its minimum. With "
    "reversed shear and negative safety factor, this is a different surface "
    "from minimum_absolute_safety_factor, where the absolute value is "
    "minimum, and it is distinct from minimum_safety_factor, which is the "
    "value rather than a locus."
)
FLUX_EXPANSION_FACTOR_DEFINITION = (
    "The poloidal magnetic-field strength on the separatrix at the outboard "
    "midplane, divided by the poloidal magnetic-field strength at the "
    "location the name states, on the same flux surface. It expresses how "
    "much the flux bundle expands between the midplane and that location, so "
    "it exceeds one where the flux bundle widens toward a divertor target. "
    "The reference location and the direction are part of the definition and "
    "are never left to a name."
)


@pytest.mark.parametrize(
    ("token", "definition"),
    (
        ("effective_plasma_boundary", EFFECTIVE_PLASMA_BOUNDARY_DEFINITION),
        ("safety_factor_minimum_position", SAFETY_FACTOR_MINIMUM_POSITION_DEFINITION),
    ),
)
def test_position_locus_is_registered_with_its_definition(
    token: str, definition: str
) -> None:
    locus = load_locus_registry().loci[token]

    assert locus.type == "position"
    assert locus.allowed_relations == ["at", "of"]
    assert locus.definition == definition


def test_flux_expansion_factor_is_a_documented_scalar_base() -> None:
    base = load_physical_bases().bases["flux_expansion_factor"]

    assert base.kind == "scalar"
    assert base.definition == FLUX_EXPANSION_FACTOR_DEFINITION


@pytest.mark.parametrize(
    "name",
    (
        "pressure_at_effective_plasma_boundary",
        "density_at_effective_plasma_boundary",
        "safety_factor_at_safety_factor_minimum_position",
        "normalized_poloidal_flux_coordinate_at_safety_factor_minimum_position",
        "flux_expansion_factor_at_limiter",
        "flux_expansion_factor_of_divertor_target",
    ),
)
def test_unblocked_spelling_parses_strictly_and_round_trips(name: str) -> None:
    assert compose(parse(name, strict=True).ir) == name


def test_effective_plasma_boundary_is_an_at_locus_distinct_from_plasma_boundary() -> (
    None
):
    parsed = parse("pressure_at_effective_plasma_boundary", strict=True)

    assert parsed.ir.locus is not None
    assert parsed.ir.locus.token == "effective_plasma_boundary"
    assert parsed.ir.locus.type is LocusType.POSITION
    assert parsed.ir.locus.relation is LocusRelation.AT

    boundary = load_locus_registry().loci["plasma_boundary"]
    assert "last closed" in boundary.definition.casefold()


def test_safety_factor_minimum_position_is_distinct_from_the_absolute_minimum() -> None:
    registry = load_locus_registry()

    assert {"minimum_absolute_safety_factor", "safety_factor_minimum_position"} <= set(
        registry.loci
    )
    assert "absolute" in registry.loci["minimum_absolute_safety_factor"].definition
    assert "minimum_safety_factor" not in registry.loci


def test_minimum_safety_factor_is_refused_as_a_locus() -> None:
    with pytest.raises(ParseError):
        parse("safety_factor_at_minimum_safety_factor", strict=True)


@pytest.mark.parametrize(
    ("name", "base", "locus"),
    (
        ("pressure_at_plasma_boundary", "pressure", "plasma_boundary"),
        (
            "safety_factor_at_minimum_absolute_safety_factor",
            "safety_factor",
            "minimum_absolute_safety_factor",
        ),
    ),
)
def test_existing_spellings_keep_their_parts(name: str, base: str, locus: str) -> None:
    parsed = parse(name, strict=True)

    assert parsed.ir.base is not None
    assert parsed.ir.base.token == base
    assert parsed.ir.locus is not None
    assert parsed.ir.locus.token == locus
