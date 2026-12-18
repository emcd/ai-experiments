## Why

The template cutover preserved the existing gates while measuring the
remaining lint debt. Finish adopting the standard checks from
`python-project-common` v1.64.0 so they pass locally and in CI.

## What Changes

- Clear import-order, dead-code, module-size, and candidate Pyright
  findings in independently verifiable batches.
- Adopt the template's fragment validator and enable each standard check
  once its intended scope passes. Retain existing checks during rollout.
- Keep the established Ruff scope and style decisions. Require evidence
  for exemptions where static checks cannot see runtime contracts.

## Capabilities

### Modified Capabilities

- `python-project-tooling`: Require the standard template lint suite after
  the staged cleanup.

## Impact

Development tooling, CI, and source maintenance. Preserve application
behavior, supported interpreters, package contents, and release policy.
