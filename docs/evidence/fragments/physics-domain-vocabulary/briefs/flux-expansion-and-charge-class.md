# Brief: the flux-expansion triple and the species charge class

The authority is `docs/plans/physics-domain-vocabulary.html` sections 4 and 5 at your base revision.
The plan states each endpoint. This brief gives the reuse map and the must-nots, and never overrides
the plan.

## Reuse map

- Section 3 landed the pattern both sections follow (commit `e00fb64`): terms registered in
  `imas_standard_names/grammar/vocabularies/physical_bases.yml` and `locus_registry.yml`, the
  generated `imas_standard_names/grammar/model_types.py` rebuilt through the repository's own build
  step, and a contract test in `tests/grammar/test_effective_boundary_and_flux_expansion_terms.py`.
  Extend that test file for section 4 rather than writing a parallel one, and follow its shape for
  section 5.
- Section 4: `flux_expansion_factor` is already a registered physical base with section 3's single
  definition. Replace that definition with the total's, and register the toroidal and poloidal
  quantities so that the parse names each as a scalar quantity. `toroidal` and `poloidal` are
  registered component tokens for vector bases (`components.yml`); the endpoint requires that no
  parse reads them as a component of `flux_expansion_factor`, so check how the parser resolves a
  base that begins with a component word before choosing how to register them.
- Section 5: subjects live in `imas_standard_names/grammar/vocabularies/subjects.yml`, mirrored from
  the `Subject` enum in `grammar/model_types.py`. The fuel-isotope and impurity-element groups are
  the two comment-delimited blocks headed `Fusion fuel + isotopes` and `Impurity elements`;
  `alpha_particle` sits in the first block and gains neither form. Existing qualified subjects such
  as `ion_state`, `ion_charge_state`, `impurity_ion` and `neutral_state` must keep their meaning.
- Section 5 adds no subject token. `AGENTS.md` (rule 2 of the composition rules) keeps `ion` and
  `electron` as independent axes, and `subjects.yml` keeps subjects to species and entities, so the
  charge class is a separate part of the parse. Find the existing segment whose slot follows the
  subject, or the nearest one, before adding a new segment; a new segment is the last resort and the
  manifest says why no existing one fits.
- The collision list for section 5 is the 3,149 live imas-codex names in
  `/home/ITER/mcintos/Code/.reckon-worktrees/imas-codex-c994bf55fb01/8e101d1f-e306-47cb-a56a-48cba5e5c742/grammar-repair-rules/docs/evidence/fragments/sn-case-file-generation/`
  (`grammar-reading-checks.json`, the collision check, and `grammar-reading-checks.py` that produced it). Read it; never write there.

## Must not

- Change the physics-domain vocabulary (section 1, landed).
- Change the meaning of any registered term other than `flux_expansion_factor`'s definition.
- Tag a release. Section 2 is the coordinator's.
- Hand-edit a generated module.

## Gate

Run the whole suite at base and at head on `all_debug` or `rigel`, never on the fleet node, one log
per arm, with `UV_PROJECT_ENVIRONMENT` set to the main checkout's `.venv` and `--no-sync`. Commit the
logs under `docs/evidence/fragments/physics-domain-vocabulary/`.
