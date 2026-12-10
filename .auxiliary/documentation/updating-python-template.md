# Updating the Python project template

The Python template uses `.auxiliary/configuration/copier-answers.yaml`.
Its source is `gh:emcd/python-project-common`; the initial pin is `v1.64.0`.
The agents-common update procedure is separate.

## Ownership decisions

| Rendered paths | Adoption decision |
| --- | --- |
| Python answers, `.editorconfig`, `pyproject.toml`, pre-commit configuration | Hand-merge. Keep project metadata, dependencies, package mappings, validation rules, and all existing hook stages. |
| `.github/workflows/core--initializer.yaml`, `claude.yaml` | Keep the existing callers and interpreter descriptors. |
| `tester.yaml`, documentation scaffold | Adapt to the existing checks and documentation. Use the pinned template setup action; retain read-only CI and local build validation. |
| `releaser.yaml`, candidate lint scripts and rule changes | Omit. Release and Pages publication are disabled; stricter checks require separate approval. |
| `sources/aiwb/**`, `tests/**`, `data/**` | Keep application content. Do not add template placeholders, alter package typing claims, or replace entry points. |
| `README.rst`, `LICENSE.txt` | Keep the project's existing README and license. |
| `.gitignore`, `.gitattributes`, `.auxiliary/.gitignore`, `.auxiliary/scribbles/.gitignore`, other scratch scaffolding | Keep the existing local policies and agent-managed paths. |

## Rehearse and update

1. Start with a clean disposable Git checkout. Inspect the target tag's
   Copier tasks and migrations before allowing them to run. Render that tag
   separately for comparison; do not copy over a populated checkout.
2. Use the Python answers explicitly, for example:
   `copier update --answers-file .auxiliary/configuration/copier-answers.yaml --vcs-ref <tag> --skip-answered`.
   First rehearse the adopted tag to catch drift in the recorded baseline.
3. Inspect the full diff and any conflict or reject files. Preserve the
   ownership decisions above, both answers lineages, and the Python 3.12
   and 3.13 validation targets. Review workflow permissions and publishing
   behavior explicitly.
4. Run the existing hooks and both QA environments, then build the wheel
   and docs. Compare wheel entry points, dependency metadata, package
   identity, and bundled data with the pre-update build.

If an update must be rolled back, revert its answers and coupled tooling,
workflow, or documentation changes together. Keep the independent agents
template and Python version baseline in place.
