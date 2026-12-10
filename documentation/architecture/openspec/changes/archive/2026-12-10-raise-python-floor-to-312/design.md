## Context

The dataclass fixes in `76c25dc` cleared the Python 3.12 test blocker.
The shared workflow initializer already advertises Python 3.13, but its
Hatch QA environment is missing. The initializer's first version is the
one used by the Claude workflow.

## Goals / Non-Goals

- Set 3.12 as the minimum and the default; align the declared test targets.
- Preserve dependencies (including backports), application source, packaging
  layout, linter rules, and entry points. Do not adopt Copier or replace
  `icecream` in this change.

## Decisions

- Keep 3.13 as an existing workflow target and add its matching Hatch QA
  matrix entry; do not introduce additional targets. Keep 3.12 first so the
  workflow that consumes the first version uses the minimum. Remove PyPy
  3.10 and its platform exclusion without changing the reusable initializer's
  output shape.
- Leave the legacy Conda environment untouched; it is not a supported
  installation path for this baseline.
- Remove the `PERF203` suppression that is no longer needed under the new
  Ruff target. Keep the rule set unchanged.
- Verify the wheel's metadata and compare its entry points and bundled-data
  paths with the existing package. Record any platform or environment that
  could not be exercised rather than inferring validation from configuration.

## Risks / Trade-offs

- Existing environments may use the old interpreter. Document the upgrade and
  how to recreate the affected Hatch environments.
- Dependency resolution on a new interpreter may expose unrelated failures.
  Report them before changing dependency bounds or widening the patch.

## Migration Plan

Apply the metadata and tooling changes together. If rollout must be reversed,
revert those changes together; retain the compatibility fixes in `76c25dc`.
