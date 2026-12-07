from __future__ import annotations

import importlib


def test_installed_packages_are_importable_from_project_root():
    assert importlib.import_module("skysense")
    api = importlib.import_module("api.main")
    assert api.app.title == "SkySense Climate Intelligence API"
