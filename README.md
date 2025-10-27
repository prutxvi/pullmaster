# PullMaster

PullMaster is an AI-powered trainer for tracking and improving pulling exercises (pull-ups, rows, lat pulldowns, etc.).

This repository contains a desktop application with an AI backend that analyzes user poses using MediaPipe and provides real-time feedback via a PyQt5 UI.

## Project structure

- `main.py` — Application entry point (starts the PyQt UI)
- `backend/` — AI processing and data-management components
- `ui/` — PyQt5-based user interface
- `assets/` — Icons and sounds used by UI
- `requirements.txt` — Python dependencies

## Quick start (Windows / PowerShell)

1. Create and activate a virtual environment (recommended):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Run the app:

```powershell
python main.py
```

Notes:
- If you don't need the UI and just want to run backend checks, you can import and instantiate backend classes directly.

## Development

- Format code with your preferred formatter (black, ruff, isort, etc.).
- Add unit tests to the `tests/` directory and run them with `pytest`.

## Tests

Run the test suite (from project root):

```powershell
pip install pytest
pytest -q
```

## CI

This repository includes a basic GitHub Actions workflow that lints/compiles and runs tests on push.

## Contributing

See `CONTRIBUTING.md` for guidelines.

## License

This project is licensed under the MIT License — see `LICENSE`.

## How to push to GitHub (PowerShell)

Assuming you already have a GitHub repository created and `origin` remote URL available.

```powershell
# Initialize git (if not already initialized)
git init
git add .
git commit -m "chore: initial project structure and README"
# Add remote (replace URL)
git remote add origin https://github.com/<your-username>/PullMaster.git
# Push to main branch
git branch -M main
git push -u origin main
```

If you want me to run these steps locally, tell me the remote repo URL and I can run the appropriate git commands for you.
