## 1. Establish the adoption baseline

- [x] 1.1 Render the canonical v1.64.0 tag in scratch with updated project
  answers. Audit collisions and compare against the merged 3.12 baseline.
- [x] 1.2 Capture the current required checks and package build on Python
  3.12; record versions and dependency resolution for like-for-like probes.

## 2. Adopt answers, tooling, and hooks

- [x] 2.1 Hand-merge Python answers and development configuration. Preserve
  application metadata, dependencies, entry points, data mapping, and agent
  answers; carry forward existing hook stages and validation rules.
- [x] 2.2 Run existing hooks, lint and type checks, and tests on 3.12 and
  3.13. Compare wheel metadata, entry points, and data with the baseline.
- [x] 2.3 Measure candidate Ruff, Pyright, isort, Vulture, docs and module-size
  checks in isolated conditions. Record proposed follow-ups or scoped
  exceptions; do not enable new required gates in this change.

## 3. Adopt validation workflows and update guidance

- [x] 3.1 Reconcile workflow callers, supported interpreter targets, and
  the documentation scaffold. Ensure uploads and deployments remain disabled.
- [x] 3.2 Validate workflow wiring and build docs, wheel and sdist without
  publication. Report any hosted or platform checks not exercised.
- [x] 3.3 Document ownership and update/rollback steps, rehearse the adopted
  answers in a clean disposable checkout, and confirm protected paths are
  unchanged or conflicts are explicitly documented and resolved.
