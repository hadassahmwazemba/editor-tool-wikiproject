"""Unit tests for the Translation Tool's helper functions."""
import pandas as pd
import pytest

from translation_utils import (
    aggregate_demand,
    decode_title,
    make_url_title,
    normalize_text,
    parse_wikis,
    remove_already_translated,
)


def make_views(rows):
    return pd.DataFrame(rows, columns=["Item_ID", "Page_Title", "language", "Project", "Views"])


def test_normalize_text_trims_and_lowercases():
    assert normalize_text("  English ") == "english"


@pytest.mark.parametrize("raw, expected", [
    ("Cecil_Rhodes", "Cecil Rhodes"),
    ("AlgÃ©rie", "Algérie"),                 # broken encoding is repaired
    ("Alg%C3%A9rie", "Algérie"),             # percent-encoding is decoded
    (r"Alg\u00e9rie", "Algérie"),            # literal unicode escape is decoded
    ("Côte_d'Ivoire", "Côte d'Ivoire"),      # correct accents are left alone
    ("مصر", "مصر"),                          # Arabic titles are left alone
])
def test_decode_title(raw, expected):
    assert decode_title(raw) == expected


def test_make_url_title_encodes_accents_and_spaces():
    assert make_url_title("Côte d'Ivoire") == "C%C3%B4te_d'Ivoire"


def test_aggregate_demand_sums_views_and_ranks_articles():
    result = aggregate_demand(make_views([
        ("Q1", "Nairobi", "English", "en.wikipedia", 100),
        ("Q2", "Kenya", "English", "en.wikipedia", 250),
        ("Q1", "Nairobi", "English", "en.wikipedia", 50),
    ]))

    assert result["Page_Title"].tolist() == ["Kenya", "Nairobi"]
    assert result["Views"].tolist() == [250, 150]


def test_aggregate_demand_keeps_languages_separate():
    result = aggregate_demand(make_views([
        ("Q1", "Rwanda", "English", "en.wikipedia", 100),
        ("Q1", "Rwanda", "French", "fr.wikipedia", 40),
    ]))

    assert result.groupby("language")["Views"].sum().to_dict() == {"English": 100, "French": 40}


def test_parse_wikis_reads_the_language_versions():
    assert parse_wikis("{'enwiki': 'Kenya', 'swwiki': 'Kenya'}") == {"enwiki", "swwiki"}


def test_parse_wikis_handles_bad_text():
    assert parse_wikis("not a dictionary") == set()


def test_remove_already_translated():
    articles = make_views([
        ("Q1", "Cleopatra", "English", "en.wikipedia", 300),
        ("Q2", "SportPesa", "English", "en.wikipedia", 200),
        ("Q3", "Unknown", "English", "en.wikipedia", 100),
    ])
    wikis_by_item = {"Q1": {"enwiki", "swwiki"}, "Q2": {"enwiki"}}  # nothing known about Q3

    result = remove_already_translated(articles, wikis_by_item, "sw")

    assert result["Page_Title"].tolist() == ["SportPesa", "Unknown"]
