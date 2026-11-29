from pathlib import Path

import pytest

yaml = pytest.importorskip("yaml")

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / ".github" / "dependabot.yml"


def load():
    return yaml.safe_load(CONFIG.read_text())


def test_version_and_ecosystems():
    cfg = load()
    assert cfg["version"] == 2
    expected = {"pip", "docker"}
    if (ROOT / ".github" / "workflows").exists():
        expected.add("github-actions")
    assert {u["package-ecosystem"] for u in cfg["updates"]} == expected


def test_entry_settings():
    for u in load()["updates"]:
        assert u["schedule"] == {
            "interval": "monthly",
            "time": "06:00",
            "timezone": "Europe/Athens",
        }
        assert u["open-pull-requests-limit"] == 2
        assert len(u["groups"]) == 1
        assert next(iter(u["groups"].values()))["patterns"] == ["*"]
        assert u["commit-message"]["prefix"] == "deps"


def test_directories_contain_manifests():
    names = {"pip": "requirements.txt", "docker": "Dockerfile"}
    for u in load()["updates"]:
        d = ROOT / u["directory"].lstrip("/")
        assert (d / names[u["package-ecosystem"]]).is_file()
