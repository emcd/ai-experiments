## Context

`4a97396` establishes Python 3.12 as the minimum and retains the 3.13 QA
target. The feasibility render has 42 files, 13 colliding with tracked
paths, including application initializer/import files. The scratch answers
point to a local checkout and list only Python 3.12. They cannot be copied
into the repository as-is.

Earlier candidate-policy probes found thousands of Pyright diagnostics,
mostly unknown-type cascades, a small set of Ruff differences including
the existing `ic` builtin, and a module-size violation in `gui/layouts.py`.
Counts vary with source revision and dependency resolution. They are
triage evidence, not a baseline for enforcing new gates.

## Goals / Non-Goals

Adopt reproducible template lineage, preserve existing application contracts
and checks, and make CI/documentation build adoption independently
reviewable. Do not change the agent template, application dependencies,
runtime floor, debug API, or route implementation. Do not publish packages
or deploy documentation.

## Decisions

1. **Render separately and hand-merge.** Render canonical
   `gh:emcd/python-project-common` at `v1.64.0` in scratch. Preserve the
   `ai-experiments` repository name and `aiwb` distribution/package names.
   Record 3.12 and 3.13, data resources on, and publication, injected
   foundations, and Rust off. Use the Python template's
   `.auxiliary/configuration/copier-answers.yaml`, separate from
   `copier-answers--agents.yaml`. Audit collisions and record ownership:
   application source, version, README, tests and metadata remain
   project-owned; common Python tooling is template-derived; existing
   agent assets remain agent-template-owned. Do not overwrite the checkout.

2. **Preserve existing gates on adoption.** Hand-merge Hatch/tooling
   configuration and retain the current Ruff and Pyright rules and
   pre-commit, post-merge, and pre-push checks. Run candidate changes
   separately against the same revision, interpreter, resolved dependencies,
   and tool versions. Measure Pyright, Ruff, isort, Vulture, documentation
   checks and the module-size limit; record commands, scope and reproducible
   counts. Start with the current gate as the floor. A stricter rule is
   eligible for enforcement only once it is clean on its documented scope
   or has a reviewed, narrowly scoped exception with an owner and removal
   criterion. Do not use blanket suppressions, hide current failures, or
   require a mass annotation pass. Leave candidate enforcement to a
   separately approved follow-up.

3. **Reconcile workflows and documentation after tooling.** Check the
   reusable workflows' actual command, output, permission, and interpreter
   contracts before wiring callers. Preserve the supported matrix and
   existing Claude workflow behavior. Add only the documentation scaffold
   needed to build existing project docs and keep the README. Test docs
   and wheel builds without publication. Review release triggers and
   permissions rather than assuming the answer flag disables every
   publishing path; no upload or Pages deployment is in scope.

4. **Prove updates in scratch.** Document the ownership map and update
   procedure outside the agent-template-owned guide. Rehearse against a
   clean disposable Git checkout with the adopted answers. Check a
   pinned-ref update for unexpected drift before attempting any subsequent
   tag. Inspect template tasks and migrations before trusting them; report
   conflicts and protected-path changes rather than accepting generated
   replacements.

## Risks / Trade-offs

- A hand-merge creates deliberate divergence. Record each kept or omitted
  collision so future updates can distinguish project ownership from drift.
- A new reusable workflow can impose stricter checks indirectly. Verify
  commands and permissions before making it a required workflow; report
  hosted checks that could not be exercised.
- Browser provisioning is independent of this cutover. Validate entry
  points and package contents without requiring a live model or GUI smoke.

## Migration Plan

Land answers, tooling and hooks as one reviewable stage; land workflow
and documentation wiring separately after local validation. If either
stage must be backed out, revert its coupled files together. Leave the
Python 3.12 baseline and agent-template lineage in place.
