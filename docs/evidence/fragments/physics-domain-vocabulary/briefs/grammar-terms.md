# Brief: the grammar gains the three ruled terms

The authority is `docs/plans/physics-domain-vocabulary.html` section 3 at your base revision. The
plan states the endpoint. This brief gives the inputs and the reuse map, and it never overrides the plan.

## Inputs

- The proposal, with each term's segment, defining sentence, nearest existing term and the
  spellings it unblocks:
  `/home/ITER/mcintos/Code/.reckon-worktrees/imas-codex-c994bf55fb01/8e101d1f-e306-47cb-a56a-48cba5e5c742/grammar-repair-rules/docs/evidence/fragments/sn-case-file-generation/grammar-reading-additions.json`
  (read its `terms` list only; `rules` and `conventions` are not part of this section).
- The page that presents it, with the collision check and the augmented run that already
  generated all six spellings in a scratch copy of grammar 0.11.1:
  `.../grammar-repair-rules/docs/evidence/fragments/sn-case-file-generation/grammar-repair-rules.html`
  and `grammar-reading-augmented.py` beside it. These live in an imas-codex worktree; read
  them, never write there.

## Reuse map

- Position loci are registered in `imas_standard_names/grammar/vocabularies/locus_registry.yml`.
  `minimum_absolute_safety_factor` is the nearest precedent for `safety_factor_minimum_position`,
  and `tests/grammar/test_minimum_absolute_safety_factor_locus.py` is the precedent for a locus
  contract test. Follow its shape for the new pins.
- Physical bases and their documented definitions follow the existing vocabulary files under
  `imas_standard_names/grammar/vocabularies/`. Find where a current physical base such as
  `magnetic_field` is registered and documented, and add `flux_expansion_factor` the same way.
- If a generated module such as `grammar/model_types.py` is rebuilt from the vocabulary,
  regenerate it through the repository's own build step. Never hand-edit it.

## Must not

- Change the meaning or spelling of `plasma_boundary`, `minimum_absolute_safety_factor` or
  `separatrix`.
- Register `minimum_safety_factor` as a locus.
- Touch the physics-domain vocabulary. Section 1 owns it, and a concurrent node may be editing
  it.
- Tag a release. Section 2 is the coordinator's.

## Gate

Run the whole suite at base and at head on `all_debug` or `rigel`, never on the fleet node,
with one log for each arm. Pass `UV_PROJECT_ENVIRONMENT` set to the main checkout's `.venv` and
use `--no-sync`. Commit the two plan logs under `docs/evidence/fragments/physics-domain-vocabulary/`.
