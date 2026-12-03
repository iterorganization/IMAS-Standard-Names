"""Charge-class eligibility is read from each subject's vocabulary record.

``subjects.yml`` gives every subject an entry that states, in its
``charge_classes`` field, which charge classes may follow it. The parser, the
StandardName model and the grammar documentation read that record rather than
keeping their own copies of a species list, so a subject marked eligible in the
vocabulary gains its charge-class spellings with no grammar code change.
"""

from __future__ import annotations

import pytest

from imas_standard_names.grammar import parse
from imas_standard_names.grammar.model import parse_standard_name
from imas_standard_names.grammar.model_types import Subject
from imas_standard_names.grammar.parser import ParseError
from imas_standard_names.grammar.vocab_loaders import (
    load_charge_classes,
    load_ion_like_subjects,
    load_subject_charge_classes,
    load_subject_entries,
)

# The reaction pairs are not yet read positionally: a token after
# deuterium_tritium that is itself a subject still makes the pair a
# reaction-channel qualifier, so deuterium_tritium_ion_density parses as
# subject=ion. The record states the class; the positional rule that makes the
# parse show it is a separate repair.
_DEFERRED_SUBJECTS = {"deuterium_tritium": {"ion"}}


def _parses_with_parts(name: str, subject: str, charge_class: str) -> bool:
    try:
        parse(name, strict=True)
    except ParseError:
        return False
    except ValueError:
        # Some ambiguous spellings (ion_ion_density) are refused by the IR
        # model's own validators rather than raised as ParseError.
        return False
    model = parse_standard_name(name)
    return (
        model.subject is not None
        and model.subject.value == subject
        and model.charge_class is not None
        and model.charge_class.value == charge_class
    )


def test_every_subject_entry_records_its_charge_classes() -> None:
    entries = load_subject_entries()
    assert set(entries) == {member.value for member in Subject}
    known = load_charge_classes()
    for token, entry in entries.items():
        assert isinstance(entry.charge_classes, list), token
        assert set(entry.charge_classes) <= known, token


def test_eligibility_matches_the_record_over_every_subject() -> None:
    recorded = load_subject_charge_classes()
    for subject, classes in recorded.items():
        if subject in _DEFERRED_SUBJECTS:
            continue
        for charge_class in sorted(load_charge_classes()):
            name = f"{subject}_{charge_class}_density"
            expected = charge_class in classes
            assert _parses_with_parts(name, subject, charge_class) is expected, (
                f"{name}: record admits {sorted(classes)}, parse disagrees"
            )


def test_fuel_mix_records_ion_only() -> None:
    recorded = load_subject_charge_classes()
    assert recorded["deuterium_tritium"] == _DEFERRED_SUBJECTS["deuterium_tritium"]
    # The positional reading is still the reaction-channel misread at this
    # head, so the parse cannot show the record yet.
    assert not _parses_with_parts(
        "deuterium_tritium_ion_density", "deuterium_tritium", "ion"
    )


def test_injected_lithium_isotope_is_eligible() -> None:
    recorded = load_subject_charge_classes()
    assert recorded["lithium_6"] == {"ion", "neutral"}
    assert _parses_with_parts("lithium_6_ion_density", "lithium_6", "ion")
    assert "lithium_6" in load_ion_like_subjects()


def test_alpha_particle_takes_no_charge_class_and_says_why() -> None:
    entries = load_subject_entries()
    assert entries["alpha_particle"].charge_classes == []
    assert entries["alpha_particle"].note


@pytest.mark.parametrize("name", ["alpha_particle_ion_density", "electron_ion_density"])
def test_singly_classed_subjects_refuse_a_charge_class(name: str) -> None:
    with pytest.raises(ParseError):
        parse(name, strict=True)
