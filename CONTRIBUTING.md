# Contributing to PullMaster

Thanks for your interest in contributing! Please follow these guidelines to make collaborating smoother.

## Code style

- Use 4-space indentation.
- Keep functions small and focused.
- Write docstrings for public functions and classes.
- Use type hints where appropriate.

We recommend installing and using formatters and linters (optional):

```powershell
pip install black ruff isort
black .
ruff check .
isort .
```

## Branching and PRs

- Create a descriptive branch: `feat/<short-desc>` or `fix/<short-desc>`.
- Open a pull request describing the change with context and testing steps.

## Tests

- Add tests to the `tests/` folder using `pytest`.
- Make sure new features include at least one test.

## Reporting issues

Open issues with steps to reproduce, expected and actual behavior, and environment details.
