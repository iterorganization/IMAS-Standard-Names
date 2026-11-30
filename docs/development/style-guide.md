# Style Guide

This guide provides authoring best practices for creating well-formed, consistent standard names.

**See also:** [Specification](specification.md) for validation rules | [Guidelines](../guidelines.md) for patterns | [Quick Start](quickstart.md) for examples

---

## Naming Rules

### Lexical Constraints

| Rule          | Requirement                                                 | Example                          |
| ------------- | ----------------------------------------------------------- | -------------------------------- |
| Characters    | Lowercase a-z, digits 0-9, underscores only                 | `electron_temperature`           |
| Start         | Must begin with a letter                                    | `1_temperature`                  |
| No            | Double underscores, trailing underscore, camelCase, hyphens | `electron__temp`                 |
| Pluralization | Use singular unless inherently plural                       | `coefficient` not `coefficients` |
| Abbreviations | Avoid unless universally canonical                          | Prefer `poloidal_field_coil`     |
| Numbers       | Use plain digits without zero padding                       | `coil_1` not `coil_01`           |

### Grammar Compliance

- Follow canonical pattern from [Specification](specification.md#canonical-pattern)
- Respect segment order (see [Grammar Reference](../grammar-reference.md#segment-order))
- Use correct templates (`of_`, `from_`, `at_`, `due_to_`)
- Choose exactly one base type (geometric_base XOR physical_base)

---

## Split Base Usage

### Geometric Base

**When to use:** Spatial/geometric quantities describing locations, shapes, extents.

**Requirements:**

- Must be qualified with `object` or `geometry` segment
- Use `coordinate` prefix for vector components (NOT `component`)
- Common tokens: `position`, `vertex`, `centroid`, `outline`, `displacement`

**Examples:**

<!-- isn-authoring-examples:start -->
```text
position_of_flux_loop
radial_position_of_flux_loop
vertex_of_plasma_boundary
centroid_of_divertor_tile
```
<!-- isn-authoring-examples:end -->

### Physical Base

**When to use:** Physical measurements, fields, hardware properties.

**Requirements:**

- Closed vocabulary defined in `physical_bases.yml`
- Use `component` prefix for physical vector components
- Can combine with `object`, `source`, `position`, `geometry`, `process`

**Examples:**

<!-- isn-authoring-examples:start -->
```text
electron_temperature
radial_magnetic_field
voltage_of_flux_loop
area_of_poloidal_magnetic_field_probe
electron_temperature_at_magnetic_axis
```
<!-- isn-authoring-examples:end -->

---

## Segment Distinctions

### component vs coordinate

| Segment    | Use With       | Pattern              | Example                        |
| ---------- | -------------- | -------------------- | ------------------------------ |
| component  | physical_base  | `{axis}_{physical}`  | `radial_magnetic_field`        |
| coordinate | geometric_base | `{axis}_{geometric}` | `radial_position_of_flux_loop` |

### Instrument and hardware relations

Use the `of_<entity>` postfix for both dynamic signals and intrinsic hardware
properties when authoring names. The device-prefix segment remains parseable
only for compatibility with existing names.

| Form          | Pattern/Template        | Meaning                         | Example                |
| ------------- | ----------------------- | ------------------------------- | ---------------------- |
| object locus  | `{quantity}_of_{entity}` | Preferred instrument relation   | `voltage_of_flux_loop` |
| device prefix | `{device}_{quantity}`    | Compatibility parsing only      | `flux_loop_voltage`    |

```text
voltage_of_flux_loop                     (signal associated with the loop)
area_of_flux_loop                        (intrinsic property of object)
current_of_poloidal_field_coil           (intrinsic property of coil)
```

### of_geometry vs at_position

| Segment  | Template     | Meaning                              | Example                                 |
| -------- | ------------ | ------------------------------------ | --------------------------------------- |
| geometry | `of_{token}` | Geometric property OF spatial object | `radial_coordinate_of_plasma_boundary`  |
| position | `at_{token}` | Field quantity evaluated AT location | `electron_temperature_at_magnetic_axis` |

**Same token, different prepositions:**

```text
radial_coordinate_of_plasma_boundary      (radial coordinate of the boundary)
electron_temperature_at_plasma_boundary   (field evaluated at the boundary)
```

---

## YAML Field Guidelines

### Required Fields

```yaml
name: <follows grammar>
kind: scalar
unit: <SI-consistent>
description: <concise, starts with capital>
tags: [<primary_tag>, <secondary_tags...>]
status: draft | active | deprecated
```

### Field Rules

| Field         | Rule                                                           | Example                               |
| ------------- | -------------------------------------------------------------- | ------------------------------------- |
| `name`        | Must match grammar exactly                                     | `radial_magnetic_field`               |
| `kind`        | `scalar` for all entries (vector metadata is inferred)         | `scalar`                              |
| `unit`        | SI symbols, use `.` for multiplication, `^` for powers         | `T`, `eV`, `m.s^-1`                   |
| `status`      | `draft` `active` `deprecated` `superseded`                     | `draft`                               |
| `physics_domain` | Required `PhysicsDomain` enum value                         | `plasma_state`                 |
| `tags`        | Optional secondary cross-cutting classification               | `[measured, geometry]`                |
| `description` | 120 chars, begins with capital, no trailing period if fragment | `Radial component of magnetic field.` |

### Physics Domain and Tags

**`physics_domain`** is a required field that classifies the entry using the `PhysicsDomain` enum (30 values, e.g., `plasma_state`, `magnetics`, `equilibrium`).

**`tags`** is optional and used only for secondary cross-cutting classification (e.g., `measured`, `geometry`, `cylindrical_coordinates`, `derived`). Tags have no required ordering.

**Example:**

```yaml
physics_domain: plasma_state
tags: [measured, geometry]
```

---

## Documentation Guidelines

**Standalone Documentation:** Documentation should be self-contained and comprehensive. When documenting sign conventions, coordinate systems, or physical definitions, define them explicitly within the documentation text rather than relying on bare external references.

**Best Practices:**

- Define sign conventions explicitly: "Sign convention: Positive when normal to loop points downward (negative Z direction)."
- Document coordinate system conventions fully within the documentation text
- Make documentation understandable without consulting external sources
- When concepts align with IMAS Data Dictionary or other standards, extract and expand the physics content to make it standalone
- Use inline links `[standard_name](#standard_name)` for cross-references to other standard names

**Avoid:**

- Bare references like "see IMAS DD" or "follows COCOS convention" without explanation
- Statements like "refer to [external source]" without providing the actual information
- Assuming readers have access to external documentation

---

## Anti-Patterns

| Invalid                                  | Problem                    | Correct                               |
| ---------------------------------------- | -------------------------- | ------------------------------------- |
| `radial_component_of_magnetic_field`     | Retired long projection    | `radial_magnetic_field`               |
| `magnetic_field_radial_component`        | Wrong segment order        | `radial_magnetic_field`               |
| `radial_component_of_position`           | Component with geometric   | `radial_position_of_flux_loop`        |
| `radial_position_component_of_flux_loop` | Coordinate with component  | `radial_position_of_flux_loop`        |
| `voltage_from_flux_loop`                 | Wrong relation marker      | `voltage_of_flux_loop`                |
| `flux_loop_voltage`                      | Compatibility-only prefix  | `voltage_of_flux_loop`                |
| `electron_temperature_ev`                | Units in name              | `electron_temperature` (unit in YAML) |
| `pf_coil_current_1`                      | Index after quantity       | `pf_coil_1_current`                   |
| `Electron_Temperature`                   | Not lowercase              | `electron_temperature`                |
| `electron__temperature`                  | Double underscore          | `electron_temperature`                |

---

## Submission Checklist

Before proposing a new standard name:

- [ ] Name follows grammar (run validator)
- [ ] Correct base type chosen (geometric vs physical)
- [ ] Component/coordinate used correctly with base type
- [ ] object/source distinction correct
- [ ] geometry/position distinction correct
- [ ] Tags ordered correctly (primary first)
- [ ] Units SI-consistent and match IMAS DD
- [ ] Description concise and clear
- [ ] IMAS DD alignment verified
- [ ] Validator passes (exit code 0)

---

## Quick Reference

**Geometric patterns:**

```text
<coordinate>_<geometric_base>_of_<object>       radial_position_of_flux_loop
<geometric_base>_of_<geometry>                  vertex_of_plasma_boundary
```

**Physical patterns:**

```text
<subject>_<physical_base>                       electron_temperature
<component>_<physical_base>                     radial_magnetic_field
<physical_base>_of_<object>                     area_of_flux_loop / voltage_of_flux_loop
<physical_base>_at_<position>                   electron_temperature_at_magnetic_axis
<geometric_base>_of_<geometry>                  radial_coordinate_of_plasma_boundary
<physical_base>_due_to_<process>                heat_flux_due_to_conduction
```

---

## References

- [Grammar Reference](../grammar-reference.md) — Complete vocabularies
- [Specification](specification.md) — Validation rules
- [Guidelines](../guidelines.md) — Naming patterns
- [Quick Start](quickstart.md) — Step-by-step examples
- [Provenance](provenance.md) — Derived quantities
