"""Runs the real Streamlit pages on the real data and checks what the user sees."""
import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted(path.name for path in (ROOT / "pages").glob("*.py"))


@pytest.fixture(autouse=True)
def run_from_project_root(monkeypatch):
    # The pages open files with relative paths such as "data/africa.jpg".
    monkeypatch.chdir(ROOT)


def open_page(name):
    return AppTest.from_file(str(ROOT / "pages" / name), default_timeout=120).run()


@pytest.mark.parametrize("page", PAGES)
def test_page_loads_without_errors(page):
    app = open_page(page)

    assert not app.exception
    assert not app.error


def test_improvement_tool_only_recommends_articles_at_or_above_the_median():
    app = open_page("02_Article_Improvement_Tool.py")
    table = app.dataframe[0].value
    benchmark = int(app.metric[1].value.replace(",", ""))

    assert len(table) > 0
    assert (table["median_views"] >= benchmark).all()
    assert table["median_views"].is_monotonic_decreasing


def translation_tool_for(country):
    app = open_page("03_Translation_Tool.py")
    app.selectbox[0].select(country).run()
    assert not app.exception
    return app


def recommended_titles(app):
    return app.dataframe[0].value["Page_Title"].tolist()


def test_translation_tool_skips_articles_already_translated():
    # Kenya defaults to Swahili, which already has a Cleopatra article.
    assert "Cleopatra" not in recommended_titles(translation_tool_for("Kenya"))


def test_translation_tool_updates_when_the_target_language_changes():
    app = translation_tool_for("Kenya")
    app.selectbox[1].select("Kikuyu").run()

    # Kikuyu Wikipedia has no Cleopatra article in the dataset.
    assert "Cleopatra" in recommended_titles(app)


def test_every_local_language_has_a_name():
    names = json.loads((ROOT / "data/language_mapping.json").read_text(encoding="utf-8"))
    countries = json.loads((ROOT / "data/country_languages.json").read_text(encoding="utf-8"))

    assert all(code in names for codes in countries.values() for code in codes)
