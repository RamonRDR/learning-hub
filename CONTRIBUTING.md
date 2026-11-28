# Contributing

[English](CONTRIBUTING.md) · [Português](CONTRIBUTING.pt-BR.md) · [Español](CONTRIBUTING.es.md)

Run `python scripts/validate.py` and `python -m unittest discover -s tests -v` with Python 3.12. Update all three public locales together. Use a focused branch and PR; request exact-head CI and Codex Review, complete the final pre-merge audit and obtain explicit squash authorization. Verify the new main commit and CI after merge. Never push directly to main, move tags, expose secrets or change another repository without authorization. During initial CI bootstrap, repository protection must be configured separately once the check exists.

[Constitution](docs/constitution.md)
