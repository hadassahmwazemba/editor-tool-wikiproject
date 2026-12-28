import streamlit as st
import pandas as pd
import zipfile
import json
import os

from translation_utils import (
    aggregate_demand,
    decode_title,
    make_url_title,
    normalize_text,
    parse_wikis,
    remove_already_translated,
)
from ui import setup_page

setup_page("Translation Tool")


# Data Loading Functions
@st.cache_data
def load_mapping():
    mapping_path = "data/language_mapping.json"
    try:
        if os.path.exists(mapping_path):
            with open(mapping_path, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        st.error(f"Error loading language mapping: {e}")
    return {}


@st.cache_data
def load_data():
    zip_path = "data/african_countries_dpdp_views.zip"
    try:
        with zipfile.ZipFile(zip_path, "r") as zf:
            csv_files = [f for f in zf.namelist() if f.endswith(".csv")]
            if not csv_files:
                return pd.DataFrame()

            with zf.open(csv_files[0]) as f:
                df = pd.read_csv(f)

                if "Page_Title" in df.columns:
                    df["Page_Title"] = df["Page_Title"].apply(decode_title)

                return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data
def load_country_languages():
    with open("data/country_languages.json", "r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_wikis_by_item(item_ids):
    """Maps each article's Item_ID to the Wikipedias that already have it."""
    articles = pd.read_csv(
        "data/wikiproject_africa_monthlyviews.zip",
        usecols=["qid", "wikisites_titles"]
    )
    articles = articles[articles["qid"].isin(item_ids)]
    return dict(zip(articles["qid"], articles["wikisites_titles"].map(parse_wikis)))


# Initialize data
df = load_data()
lang_map = load_mapping()
country_languages = load_country_languages()
all_local_languages = sorted({code for codes in country_languages.values() for code in codes})

# Support either:
# {"en": "English", "fr": "French"}
# or
# {"English": "en", "French": "fr"}
code_to_name = {}
name_to_code = {}

if lang_map:
    sample_key = next(iter(lang_map.keys()))
    sample_val = lang_map[sample_key]

    # If keys look like language codes, assume code -> name
    if len(str(sample_key).strip()) <= 5:
        code_to_name = {
            normalize_text(k): str(v).strip()
            for k, v in lang_map.items()
        }
        name_to_code = {
            normalize_text(v): str(k).strip()
            for k, v in lang_map.items()
        }
    else:
        # Otherwise assume name -> code
        name_to_code = {
            normalize_text(k): str(v).strip()
            for k, v in lang_map.items()
        }
        code_to_name = {
            normalize_text(v): str(k).strip()
            for k, v in lang_map.items()
        }


def get_display_name(language_value):
    """
    Show readable language names in the UI.
    If the raw value is already a name, keep it readable.
    If it's a code, convert it to the full language name.
    """
    val = normalize_text(language_value)

    if val in code_to_name:
        return code_to_name[val]

    if val in name_to_code:
        return str(language_value).strip()

    return str(language_value).strip()


def resolve_language_code(language_value):
    """
    Returns the correct Wikipedia language code whether the raw value
    is already a code or is a language name.
    """
    val = normalize_text(language_value)

    # Already a language code
    if val in code_to_name:
        return val.lower()

    # Language name -> code
    if val in name_to_code:
        return name_to_code[val].lower()

    # Fallback: assume the raw value is already the code
    return val.lower()


def make_wiki_link(row):
    """
    Always create a standard Wikipedia article URL:
    https://<lang>.wikipedia.org/wiki/<title>

    This avoids accidental domains like nostalgia.wikipedia.org.
    """

    # FORCE English to use "en"
    if normalize_text(row["language"]) in {"english", "en", "eng"}:
        lang_code = "en"
    else:
        lang_code = resolve_language_code(row["language"])

    url_title = make_url_title(row["Page_Title"])
    return f"https://{lang_code}.wikipedia.org/wiki/{url_title}"


if not df.empty:
    st.title("Translation Tool", anchor=False)
    st.markdown(
        "Find articles that people in a country already read, but can't yet read in a local language."
    )

    # Filters Section
    with st.container(key="filters"):
        col_country, col_target, col_source = st.columns([1, 1, 1.4], gap="medium")

        countries = sorted(df["Country"].dropna().unique())
        selected_country = col_country.selectbox("Country", options=countries)

        target_code = col_target.selectbox(
            "Translate into",
            options=country_languages.get(selected_country, all_local_languages),
            format_func=get_display_name,
            help="Articles that already exist on this language's Wikipedia are left out."
        )

        mask = (df["Country"] == selected_country) & (df["Native"] == "Non-Native")
        translation_demand = df[mask].copy()

        wikis_by_item = load_wikis_by_item(sorted(df["Item_ID"].unique()))
        aggregated = remove_already_translated(
            aggregate_demand(translation_demand), wikis_by_item, target_code
        )
        aggregated["Language_Name"] = aggregated["language"].map(get_display_name)

        source_languages = sorted(aggregated["Language_Name"].unique())
        selected_languages = col_source.multiselect(
            "Translate from",
            options=source_languages,
            default=source_languages,
            help="The languages readers in this country are using to read these articles now."
        )

    aggregated = aggregated[aggregated["Language_Name"].isin(selected_languages)].copy()
    target_name = get_display_name(target_code)

    if not aggregated.empty:
        aggregated["wiki_url"] = aggregated.apply(make_wiki_link, axis=1)

        # Impact Metrics
        total_views = aggregated["Views"].sum()
        # An article read in two languages has two rows, but counts as one article.
        unique_items = aggregated["Item_ID"].nunique()

        st.space("small")
        m1, m2, m3 = st.columns(3, gap="large")
        m1.metric(
            "Articles to translate",
            f"{unique_items:,}",
            help=f"Articles read in {selected_country} that {target_name} Wikipedia doesn't have."
        )
        m2.metric(
            "Total views",
            f"{int(total_views):,}",
            help=f"All recorded views of these articles from {selected_country}."
        )
        m3.metric("Average views per article", f"{int(total_views / unique_items):,}")
        st.space("small")

        # Results Table
        st.subheader(f"Read in {selected_country}, missing in {target_name}", anchor=False)
        st.dataframe(
            aggregated[["Page_Title", "Views", "Language_Name", "wiki_url"]],
            width="stretch",
            hide_index=True,
            height=500,
            column_config={
                "Page_Title": st.column_config.TextColumn("Article"),
                "Views": st.column_config.ProgressColumn(
                    "Views",
                    format="localized",
                    min_value=0,
                    max_value=int(aggregated["Views"].max())
                ),
                "Language_Name": st.column_config.TextColumn("Read in", width="small"),
                "wiki_url": st.column_config.LinkColumn("Wikipedia", display_text="Open article", width="small")
            }
        )
    elif source_languages:
        st.info("Choose at least one language to translate from.")
    elif translation_demand.empty:
        st.info(f"There is no reading data in other languages for {selected_country}. Try another country.")
    else:
        st.info(f"{target_name} Wikipedia already has every article in our data for {selected_country}. Try another language.")

else:
    st.error("The reading data didn't load. Check that the files in the data folder are in place.")
