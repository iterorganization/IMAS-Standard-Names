"""Tests for the required physics-domain entry field."""

from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from imas_standard_names.catalog import build_site_dataset
from imas_standard_names.grammar.tag_types import (
    TAG_TO_PHYSICS_DOMAIN,
    PhysicsDomain,
)
from imas_standard_names.models import create_standard_name_entry
from imas_standard_names.yaml_store import YamlStore, write_catalog_yaml

_PHYSICS_DOMAIN_VALUES = frozenset(
    {
        "equilibrium",
        "transport",
        "plasma_state",
        "turbulence",
        "magnetohydrodynamics",
        "auxiliary_heating",
        "current_drive",
        "waves",
        "edge_plasma_physics",
        "plasma_wall_interactions",
        "divertor_physics",
        "fueling",
        "fast_particles",
        "runaway_electrons",
        "particle_measurement_diagnostics",
        "electromagnetic_wave_diagnostics",
        "radiation_measurement_diagnostics",
        "magnetic_field_diagnostics",
        "mechanical_measurement_diagnostics",
        "spectroscopy",
        "neutronics",
        "plasma_control",
        "machine_operations",
        "plasma_initiation",
        "magnetic_field_systems",
        "structural_components",
        "plant_systems",
        "data_management",
        "general",
        "gyrokinetics",
    }
)


def _entry_data(**overrides: str) -> dict[str, str]:
    data = {
        "name": "electron_temperature",
        "kind": "scalar",
        "physics_domain": "plasma_state",
        "description": "Electron temperature.",
        "documentation": "Kinetic temperature of the electron population.",
        "unit": "eV",
        "status": "active",
    }
    data.update(overrides)
    return data


def test_physics_domain_round_trips_through_model_and_yaml_store(
    tmp_path: Path,
) -> None:
    entry = create_standard_name_entry(_entry_data())
    assert entry.physics_domain is PhysicsDomain.PLASMA_STATE

    write_catalog_yaml(
        tmp_path / "plasma_state.yml",
        [entry.model_dump(mode="json", exclude_none=True)],
    )

    loaded = YamlStore(tmp_path).load()
    assert len(loaded) == 1
    assert loaded[0].physics_domain is PhysicsDomain.PLASMA_STATE


def test_unknown_physics_domain_names_enum_in_validation_error() -> None:
    with pytest.raises(ValidationError, match="PhysicsDomain"):
        create_standard_name_entry(_entry_data(physics_domain="unknown_domain"))


def test_missing_physics_domain_is_rejected() -> None:
    data = _entry_data()
    del data["physics_domain"]

    with pytest.raises(ValidationError) as exc_info:
        create_standard_name_entry(data)

    error = exc_info.value.errors()[0]
    assert error["loc"][-1] == "physics_domain"
    assert error["type"] == "missing"


def test_catalog_domain_grouping_uses_declared_model_field(tmp_path: Path) -> None:
    write_catalog_yaml(tmp_path / "plasma_state.yml", [_entry_data()])

    dataset = build_site_dataset(tmp_path)

    assert dataset["NAMES"][0]["category"] == "plasma_state"
    assert dataset["CATEGORIES"] == [
        {"id": "plasma_state", "label": "Plasma State", "count": 1}
    ]


def test_repository_catalog_fixtures_declare_physics_domain() -> None:
    example_root = Path("imas_standard_names/resources/standard_name_examples")
    fixture_paths = (
        sorted(Path("tests").rglob("*.yml"))
        + sorted(Path("tests").rglob("*.yaml"))
        + sorted(example_root.glob("*.yml"))
    )
    missing: list[str] = []
    mismatched: list[str] = []
    for path in fixture_paths:
        content = yaml.safe_load(path.read_text(encoding="utf-8"))
        entries = content if isinstance(content, list) else [content]
        for entry in entries:
            if not isinstance(entry, dict) or "name" not in entry:
                continue
            if "physics_domain" not in entry:
                missing.append(f"{path}:{entry['name']}")
            elif path.parent == example_root and entry["physics_domain"] != path.stem:
                mismatched.append(f"{path}:{entry['name']}")

    assert missing == []
    assert mismatched == []


def test_physics_domain_enum_pins_the_vocabulary_set() -> None:
    """The generated enumeration carries exactly the 30 physics domains."""
    assert {member.value for member in PhysicsDomain} == _PHYSICS_DOMAIN_VALUES


def test_every_tag_alias_targets_a_live_physics_domain() -> None:
    """Every tag alias resolves to a member of the PhysicsDomain enum."""
    domain_values = {member.value for member in PhysicsDomain}
    unresolved = {
        alias: target
        for alias, target in TAG_TO_PHYSICS_DOMAIN.items()
        if target not in domain_values
    }
    assert unresolved == {}


def test_validation_accepts_plasma_state_and_refuses_removed_values() -> None:
    """Validation accepts plasma_state and refuses each retired value by name."""
    entry = create_standard_name_entry(_entry_data(physics_domain="plasma_state"))
    assert entry.physics_domain is PhysicsDomain.PLASMA_STATE

    for removed in (
        "core_plasma_physics",
        "plasma_measurement_diagnostics",
        "computational_workflow",
    ):
        with pytest.raises(ValidationError, match=removed):
            create_standard_name_entry(_entry_data(physics_domain=removed))
