## Why

The Python 3.12 compatibility fix is merged and the full suite passed on
3.12.16, but installation and tooling still default to Python 3.10.
Align the supported baseline before adopting new tooling.

## What Changes

- **BREAKING**: Set the installation minimum to Python 3.12 and stop
  advertising or targeting Python 3.10 and 3.11.
- Align Hatch, the shared CI initializer, and installation guidance with
  the new minimum. Leave the legacy Conda environment out of scope.
- Verify the full suite and wheel metadata and contents on Python 3.12.

## Capabilities

### New Capabilities

- `python-runtime-baseline`: Supported installation and development baseline.

### Modified Capabilities

None.

## Impact

Users on Python 3.10 and 3.11 must upgrade before installing this revision.
Application code, distribution version, dependencies, entry points, and
bundled data remain unchanged. Template adoption and debug tooling migration
are separate changes.
