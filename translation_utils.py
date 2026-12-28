"""Text and data helpers for the Translation Tool, kept apart from the page so they can be tested."""
import ast
import codecs
from urllib.parse import quote, unquote


def normalize_text(x):
    return str(x).strip().lower()


def fix_mojibake(text):
    """
    Repairs common UTF-8 mojibake such as:
    'CÃ´te d'Ivoire' -> 'Côte d'Ivoire'
    'MÃ©morial' -> 'Mémorial'
    """
    if not isinstance(text, str):
        text = str(text)

    original = text

    # Try common bad decodings
    for enc in ("latin1", "cp1252"):
        try:
            repaired = text.encode(enc).decode("utf-8")
            text = repaired
            break
        except Exception:
            continue

    # If repair made things worse somehow, fall back
    if not text:
        return original
    return text


def decode_title(val):
    """
    Makes article titles readable by:
    - fixing UTF-8 mojibake like AlgÃ©rie -> Algérie
    - decoding unicode escape sequences like \\u00e9
    - decoding percent-encoding if present
    - replacing underscores with spaces
    """
    try:
        text = str(val)

        # 1. Decode percent-encoding first if present
        text = unquote(text)

        # 2. Fix mojibake
        text = fix_mojibake(text)

        # 3. Decode literal unicode escapes only when they are present
        if "\\u" in text or "\\x" in text:
            try:
                text = codecs.decode(text, "unicode_escape")
            except Exception:
                pass

        # Clean up formatting
        text = text.replace("_", " ").strip()

        return text
    except Exception:
        return str(val).replace("_", " ").strip()


def make_url_title(title):
    """
    Converts a readable article title into a Wikipedia-safe URL title.
    Keeps accents correctly and URL-encodes them properly.
    """
    title = str(title).strip().replace(" ", "_")
    return quote(title, safe=":/()_'-")


def aggregate_demand(translation_demand):
    """
    Totals views for each article in each language, from most to least viewed.
    An article read in English and in French gets one row per language.
    """
    return (
        translation_demand.groupby(["Item_ID", "language"], as_index=False)
        .agg({"Page_Title": "first", "Views": "sum"})
        .sort_values(by="Views", ascending=False)
    )


def parse_wikis(raw):
    """Turns "{'enwiki': 'Kenya', 'swwiki': 'Kenya'}" into {'enwiki', 'swwiki'}."""
    try:
        return set(ast.literal_eval(raw))
    except (ValueError, SyntaxError):
        return set()


def remove_already_translated(articles, wikis_by_item, target_code):
    """
    Drops articles that already exist on the target language's Wikipedia.
    Articles we have no language information for are kept.
    """
    target_wiki = target_code.replace("-", "_") + "wiki"
    already_translated = articles["Item_ID"].map(
        lambda item: target_wiki in wikis_by_item.get(item, set())
    ).astype(bool)
    return articles[~already_translated].copy()
