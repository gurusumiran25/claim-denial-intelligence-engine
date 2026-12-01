import sys
from pathlib import Path

import pytest

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = Path(__file__).resolve().parents[1] / "app"
PAGES = ["streamlit_app.py"] + [f"pages/{p.name}" for p in sorted((APP / "pages").glob("*.py"))]


@pytest.fixture(autouse=True)
def app_env(monkeypatch, tmp_path):
    monkeypatch.syspath_prepend(str(APP))
    monkeypatch.setenv("FEEDBACK_PATH", str(tmp_path / "feedback" / "feedback.csv"))
    sys.modules.pop("common", None)


@pytest.mark.parametrize("page", PAGES)
def test_every_page_runs_cleanly(page, demo_dir, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(demo_dir))
    at = AppTest.from_file(str(APP / page), default_timeout=120).run()
    assert not at.exception, [e.value for e in at.exception]


def test_pages_explain_missing_data_instead_of_crashing(tmp_path, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(tmp_path / "nothing"))
    at = AppTest.from_file(str(APP / "pages/1_Overview.py"), default_timeout=60).run()
    assert not at.exception
    assert any("No demo data" in e.value for e in at.error)


def test_feedback_button_saves_a_verdict(demo_dir, monkeypatch, tmp_path):
    monkeypatch.setenv("APP_DATA_DIR", str(demo_dir))
    path = tmp_path / "fb.csv"
    monkeypatch.setenv("FEEDBACK_PATH", str(path))
    at = AppTest.from_file(str(APP / "pages/2_Risk_queue.py"), default_timeout=120).run()
    assert not at.exception
    next(b for b in at.button if b.label == "Correct alert").click().run()
    assert path.exists() and "correct_alert" in path.read_text()


def test_appeal_page_changes_when_evidence_is_ticked(demo_dir, monkeypatch):
    monkeypatch.setenv("APP_DATA_DIR", str(demo_dir))
    at = AppTest.from_file(str(APP / "pages/6_Appeal_copilot.py"), default_timeout=120).run()
    assert not at.exception
    at.selectbox[0].select("CO-50").run()
    before = at.text_area[0].value
    assert (
        "Do not appeal yet" in before
        or "No argument" in before
        or "Basis for this request" in before
    )
    for cb in at.checkbox:
        if "medical records" in cb.label:
            cb.check()
    at.run()
    assert not at.exception
    assert (
        "Basis for this request" in at.text_area[0].value
    )  # records unlock the necessity argument
