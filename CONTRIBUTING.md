# Contributing to AutoMICE

Thanks for your interest in AutoMICE! Below are the recommended
ways to help.

## Reporting bugs / asking questions

Please use the GitHub **Issues** tab and pick one of the templates
([Bug report](.github/ISSUE_TEMPLATE/bug_report.md),
[Question](.github/ISSUE_TEMPLATE/question.md)). Including the input
volume's intensity range and shape, plus the full stderr, makes problems
much easier to diagnose.

## Pull requests

1. Fork the repository on GitHub.
2. Create a branch from `main`:
   ```bash
   git checkout -b feature/my-improvement
   ```
3. Make focused commits with descriptive messages.
4. Run a basic syntax check:
   ```bash
   python -m compileall -q automice huggingface_demo
   ```
5. Open a PR against `main` with a short description of the motivation
   and any verification you did (e.g. ran the smoke test on N volumes).

## Coding style

- Python: follow PEP 8 and keep imports sorted (alphabetical within each
  group).
- Avoid hidden side effects in `__init__.py`.
- Match the existing logging style (`[automice] ...`).
- Comments explain *why*, not *what*.

## Adding new model checkpoints

If you train a new checkpoint and want it released alongside AutoMICE:

1. Save it as a regular `state_dict` (or wrapped as `{"state_dict": ...}`).
2. Open a PR with the configuration changes (e.g. `feature_size`,
   spacing, intensity window) and a one-paragraph description of the
   training data.
3. The maintainers will validate the checkpoint and upload it to the HF
   model repo as a versioned filename (e.g. `model_v2.pt`).

## License

By contributing you agree that your contributions are licensed under the
[Apache License 2.0](LICENSE).
