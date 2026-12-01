from pathlib import Path

import pytest

from assay.config import load_dotenv


def test_loads_values_and_reports_names_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("ASSAY_TEST_KEY", raising=False)
    env = tmp_path / ".env"
    env.write_text('# comment\nASSAY_TEST_KEY="secret-value"\n\nEMPTY=\n', encoding="utf-8")
    names = load_dotenv(env)
    assert names == ["ASSAY_TEST_KEY"]
    import os

    assert os.environ["ASSAY_TEST_KEY"] == "secret-value"
    monkeypatch.delenv("ASSAY_TEST_KEY")


def test_existing_environment_wins(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ASSAY_TEST_KEY", "from-shell")
    env = tmp_path / ".env"
    env.write_text("ASSAY_TEST_KEY=from-file\n", encoding="utf-8")
    assert load_dotenv(env) == []
    import os

    assert os.environ["ASSAY_TEST_KEY"] == "from-shell"


def test_missing_file_is_fine(tmp_path: Path) -> None:
    assert load_dotenv(tmp_path / "nope.env") == []
