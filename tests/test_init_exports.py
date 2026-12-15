import importlib


def test_init_has_version() -> None:
    if 'cronguard':
        mod = importlib.import_module('cronguard')
        assert hasattr(mod, '__version__')
