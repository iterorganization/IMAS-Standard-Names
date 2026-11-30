# The vocabulary names only physics — node brief

The authority is `docs/plans/physics-domain-vocabulary.html` section 1 at your base revision. Its
done-when is the measure. This brief adds the reuse map from the design review
(r-20261129T162648479692) and the coordinates you need, so you do not have to search for them.

## Reuse map: extend these, add no new surface

| Surface | Where | What changes |
|---|---|---|
| Vocabulary source | `imas_standard_names/grammar/vocabularies/physics_domains.yml` | The 30 values and their descriptions. The `tag_aliases` block still maps `core-physics` to `core_plasma_physics` (about line 279) and `utilities` to `computational_workflow` (about line 300). Repoint them to `plasma_state` and `data_management`. Delete every per-domain IDS list, and the header comment that describes one (lines 3-4). |
| Loader | `imas_standard_names/grammar_codegen/physics_domain_spec.py` (`PhysicsDomainSpec.load`) | Delete the unused `ids_mapping` field (line 25, loaded at lines 44-54) and its docstring. |
| Renderer | `imas_standard_names/grammar_codegen/generate.py` (`render_tag_module`) | No change expected. Regenerate with `uv run build-grammar`. |
| Generated enum | `imas_standard_names/grammar/tag_types.py` | Tracked in git. Commit the regenerated file. Never hand-edit it. |
| JSON schema | `imas_standard_names/schemas/entry_schema.json` | Tracked in git. Regenerate with `uv run generate-schema`. |
| Published dataset | `imas_standard_names/catalog/dataset.py` (`build_site_dataset`, lines 1332-1340) | Its domain entries carry no `ids` key, rather than an empty list. Update `tests/catalog/test_dataset.py` to match. |
| Examples resource | `imas_standard_names/resources/standard_name_examples/core_plasma_physics.yml` | Rename it for `plasma_state`, and change its `physics_domain` values. |
| Model docstrings | `imas_standard_names/models.py` (lines 16 and 24) | Example values change to `plasma_state`. |
| User documentation | `docs/development/style-guide.md:147` ("32 values, e.g., `core_plasma_physics`"), `docs/schema.md:27`, `docs/schema_tool_redesign.md:54` | State 30 values and use a live value. Leave exactly these alone, because they record past state: `docs/plans/`, `docs/evidence/`, `docs/archive/` and `docs/catalog-expert-review-remediation.html`. Sweep every other file under `docs/`. |
| Tests | 22 test files name a removed value. Find them with `grep -ln "core_plasma_physics\|computational_workflow\|plasma_measurement_diagnostics" tests/*.py tests/*/*.py` | Change each to the live value. Do not delete a test to make it pass. |

The vocabulary contract test that pins the set is the place to add the two checks:
- every `TAG_TO_PHYSICS_DOMAIN` value is a member of `PhysicsDomain`;
- the set is exactly the 30 values.

## Questions you may not settle

- The descriptions of `plasma_state`, `transport`, `data_management` and the three edge domains state
  exactly the scopes section 1 gives. Do not widen or narrow a scope. If a scope seems wrong, report it
  in the manifest. Do not change it.
- Do not add, rename or retire any value beyond the three section 1 names.

## Gate

- Run the whole suite at base and at head, each arm as one job on `all_debug`:
  `env -u SLURM_JOB_ID -u SLURM_JOBID sbatch --partition=all_debug --time=00:59:00 --cpus-per-task=8 --mem=32G ...`.
  Use `uv run --no-sync pytest -p no:cacheprovider` with `UV_PROJECT_ENVIRONMENT` pointing at the main checkout's `.venv`.
- Give each job its own `mktemp -d /tmp/$USER-$SLURM_JOB_ID-XXXX`, removed on exit.
- Write logs under the run directory.
- Record `baseline_suite` and `after_suite` as one-line JSON with these keys: revision, command, exit_status,
  completed, failure_count, failure_ids (exact node ids) and log_path. The number that must be zero is
  added failures at head against base.
- Commit the negative-control logs (a restored `core_plasma_physics`, and a planted alias) at
  `docs/evidence/fragments/physics-domain-vocabulary/negative-control.log` and `alias-negative-control.log`.
- Write the manifest before you start any job that runs longer than a minute.
