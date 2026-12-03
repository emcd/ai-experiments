## 1. Align the supported baseline

- [x] 1.1 Set package metadata and Hatch defaults to 3.12; align the Hatch QA
  matrix and workflow interpreter descriptors without changing workflow outputs.
- [x] 1.2 Document installation and environment recreation in the README.
- [x] 1.3 Remove the obsolete `PERF203` suppression for the new target.

## 2. Validate

- [x] 2.1 Verify the default and QA interpreter selections, run the full suite
  on Python 3.12, and run the existing lint and type-check gates. Exercise the
  existing 3.13 target where available and report any validation gaps.
- [x] 2.2 Build the wheel and sdist on Python 3.12. Check `Requires-Python`,
  entry points and bundled data against the existing package, and verify the
  workflow's first target and Hatch environment mapping.
