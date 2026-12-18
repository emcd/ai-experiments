## Context

The v1.64.0 cutover kept existing gates enabled. Ruff already matches the
intended template policy with the project's existing scope and style choices.
The template also invokes isort, Pyright, fragment and module-size validation,
and runs Vulture at commit time. Its optional external Vibe Linter invocation
is commented out. Sphinx HTML is already required in hosted QA; link checking
and doctests are separate documentation validation work.

## Goals / Non-Goals

Make each standard check pass on its intended scope, then enforce it through
the normal development and CI entry points. Preserve public behavior and
keep route, dependency modernization, and documentation publication work out
of this change.

## Decisions

- Pin the candidate policy to v1.64.0 and record the source revision, selected
  paths, tool versions, and resolved environment for each baseline. Keep
  current gates running until their replacements pass.
- Divide Pyright by rule and subsystem. Start with missing generic arguments,
  then tackle common causes of unknown types before annotating downstream
  call sites. Use accurate types, verify real call paths, and preserve
  behavior. Do not count a broad ignore, cast, or `Any` as a resolved type
  contract. Review unavoidable third-party gaps individually.
- Apply isort only where imports can be reordered safely. Investigate Vulture
  findings against registration, callbacks, entry points, exports, and
  tests; document proven dynamic uses in a targeted allowlist. Keep the
  template confidence floor. Split modules at cohesive boundaries and
  preserve their caller-facing imports.
- Adopt and exercise the fragment validator with valid and invalid scratch
  fragments. Enable finished checks incrementally without lowering the
  final acceptance bar.

## Risks / Trade-offs

- Static checks can confuse dynamic use with dead code. Verify consumers
  before removing anything.
- A partial scope or a passing development probe can diverge from CI.
  Compare enumerated paths and command configuration, then validate the
  hosted Python 3.12/3.13 matrix before calling the rollout complete.
