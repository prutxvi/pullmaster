import importlib

MODULES = [
    'main',
    'backend.exercise_engine',
    'backend.pose_analyzer',
    'backend.ai_coach',
    'backend.data_manager',
    'ui.main_window',
    'ui.widgets',
    'ui.styles'
]


def test_imports():
    """Smoke test: ensure modules can be imported (syntax check).
    This does not guarantee runtime availability of optional C extensions or
    GUI backends (e.g., PyQt5) in CI.
    """
    for mod in MODULES:
        importlib.import_module(mod)
