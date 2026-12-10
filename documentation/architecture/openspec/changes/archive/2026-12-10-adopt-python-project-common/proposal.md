## Why

The Python 3.12 baseline is in place. Adopt the common Python project
template to make build, quality, and workflow configuration maintainable
without replacing the existing Workbench application.

## What Changes

- Establish Copier lineage from `python-project-common` v1.64.0 and
  hand-merge selected tooling and hook configuration.
- Reconcile CI and documentation builds in a separate stage without
  enabling publication.
- Record candidate validation findings against the current baseline before
  deciding which stricter gates can be enabled.

## Capabilities

### New Capabilities

- `python-project-tooling`: Reproducible template updates and staged
  validation for the existing Python project.

### Modified Capabilities

None. The Python runtime baseline remains unchanged.

## Impact

Changes affect project maintenance, tooling, and CI. The `aiwb` distribution
and package, application behavior, CLI/GUI entry points, and packaged data
remain intact. Dependency upgrades, broad lint cleanup, the `ictr` migration,
and the agent template are out of scope.
