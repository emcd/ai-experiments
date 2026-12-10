# Python Project Tooling

## Purpose

Maintain reproducible template updates and staged validation while preserving
the existing application package.

## Requirements

### Requirement: Reproducible Python template lineage

The project SHALL record the canonical Python template source, adopted
revision, and render answers independently of the agents template.
The update procedure SHALL identify project-owned paths and require
rehearsal in a disposable checkout before applying an update.

#### Scenario: Initial template adoption

- **WHEN** the initial render collides with an existing application file
- **THEN** adoption preserves project-owned content rather than overwriting it
- **AND** the Python and agents templates retain separate answers

### Requirement: Application package preservation

Template adoption SHALL preserve the application source, distribution
name and version, dependency and extra declarations, entry points, and
bundled resources.

#### Scenario: Comparing packages before and after adoption

- **WHEN** the wheel is built before and after the cutover
- **THEN** its application modules, package identity, dependency metadata,
  CLI and GUI entry points, and resource paths and contents are preserved

### Requirement: Staged quality and publication controls

Adoption SHALL retain existing required validation. New or stricter
checks MUST be measured under a recorded environment before they become
required. Package or documentation publication SHALL remain disabled.

#### Scenario: A stricter checker reports existing findings

- **WHEN** a candidate check reports failures outside the current gate
- **THEN** the findings are recorded for explicit follow-up rather than
  silently suppressing them or blocking the first adoption stage

#### Scenario: Validation builds run without publishing

- **WHEN** the adopted workflows validate the package and documentation
- **THEN** build validation runs without uploading packages or deploying Pages
