## 1. Establish baselines

- [x] 1.1 Record reproducible counts, versions, and scopes for the v1.64.0 checks.
- [x] 1.2 Verify the fragment validator with valid and invalid fragments.

## 2. Resolve findings in batches

- [ ] 2.1 Finish missing generic arguments by subsystem without changing behavior.
- [ ] 2.2 Resolve remaining Pyright findings by shared cause and affected scope.
- [ ] 2.3 Resolve import-order findings and verify initialization behavior.
- [ ] 2.4 Verify Vulture findings and remove dead code or document dynamic uses.
- [ ] 2.5 Split oversized modules and preserve their caller-facing contracts.

## 3. Enforce and validate

- [x] 3.1 Run the fragment validator through the local and hosted lint command.
- [ ] 3.2 Wire the remaining checks into local and CI commands as they pass.
- [ ] 3.3 Verify all checks, tests, docs, and packaging on the hosted matrix.
