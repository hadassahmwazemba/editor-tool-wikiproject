import pandas as pd
import streamlit as st

from ui import QUALITY_COLORS, quality_bar, setup_page

setup_page("Introduction")


@st.cache_data
def load_quality_counts():
    articles = pd.read_csv("data/wikiproject_africa_monthlyviews.zip", usecols=["quality"])
    counts = articles["quality"].value_counts()
    return {quality: int(counts.get(quality, 0)) for quality in QUALITY_COLORS}


# Banner
with st.container(key="hero"):
    text, photo = st.columns([1.25, 1], vertical_alignment="top", gap="medium")
    with text:
        st.title("Find the African articles Wikipedia readers need most", anchor=False)
        st.markdown(
            "This tool helps editors in WikiProject Africa choose what to work on next, "
            "using what people actually read."
        )
        with st.container(horizontal=True):
            st.page_link("pages/02_Article_Improvement_Tool.py", label="Find articles to improve")
            st.page_link("pages/03_Translation_Tool.py", label="Find articles to translate")
    with photo:
        st.image("data/africa.jpg", width="stretch")

st.markdown("By **Hadassah Mwazemba**, advised by Professor Eni Mustafaraj")
st.space("medium")

# Why it matters
counts = load_quality_counts()
total = sum(counts.values())
underdeveloped = (counts["Stub-Class"] + counts["Start-Class"]) / total

st.header(f"{underdeveloped:.0%} of rated articles are still a Stub or Start", anchor=False)
st.markdown(
    f"Wikipedia editors rate each article from Stub, the most basic, to FA, a featured article. "
    f"This is how {total:,} WikiProject Africa articles are rated:"
)
quality_bar(counts)
st.space("medium")

# How the tools work
improve, translate = st.columns(2, gap="large")
with improve:
    st.subheader("Improve an article", anchor=False)
    st.markdown("""
1. Choose a quality class, such as Start, and how important the articles are.
2. The tool finds the median monthly views for that group.
3. You get the articles at or above that median, as a list you can download.
""")
with translate:
    st.subheader("Translate an article", anchor=False)
    st.markdown("""
1. Choose a country and a local language to translate into.
2. The tool finds articles that readers there open in other languages.
3. You get the most viewed ones that your chosen language doesn't have yet.
""")
st.space("medium")

# About the WikiProject
st.subheader("What is WikiProject Africa?", anchor=False)
st.markdown(
    "WikiProject Africa is a group of volunteers who improve Wikipedia's coverage of the continent: "
    "its history, cultures, languages, geography, politics and notable people. "
    "[Visit WikiProject Africa](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_Africa)"
)
