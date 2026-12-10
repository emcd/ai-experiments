# Python Runtime Baseline

## Purpose

Keep installation, development, and CI aligned on the supported Python
baseline.

## Requirements

### Requirement: Python 3.12 minimum

The project SHALL require Python 3.12 or later in package metadata, document
that minimum, and default its development and CI tooling to Python 3.12.
Declared CI interpreter targets SHALL have corresponding Hatch QA environments.

#### Scenario: Building release metadata

- **WHEN** the wheel is built
- **THEN** its `Requires-Python` excludes 3.10 and 3.11 and permits 3.12
- **AND** existing entry points and bundled data are preserved

#### Scenario: Selecting validation interpreters

- **WHEN** Hatch chooses its default interpreter or the workflow chooses its
  first interpreter
- **THEN** it selects Python 3.12
- **AND** the workflow does not declare Python 3.10 or 3.11 targets
