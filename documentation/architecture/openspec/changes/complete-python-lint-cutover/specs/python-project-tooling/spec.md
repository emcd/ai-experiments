## ADDED Requirements

### Requirement: Standard Python template checks

The project SHALL run Ruff, isort, Pyright, fragment validation, module-size
validation, and Vulture through its development and CI validation tooling.
Template checks SHALL pass on their documented project scopes. Exemptions
MUST identify a concrete scope or runtime contract and its rationale.

#### Scenario: Validating a clean checkout

- **WHEN** the normal lint and CI commands run on a clean checkout
- **THEN** the standard checks report no failures on their documented scopes
- **AND** the existing tests, documentation build, and packaging checks
  continue to pass

#### Scenario: Static analysis cannot see a runtime use

- **WHEN** a check reports a symbol that is used dynamically
- **THEN** the use is verified and any exemption applies only to that contract
