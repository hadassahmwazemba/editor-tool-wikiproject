"""Shared look for every page: page setup, styles, and Wikipedia's quality scale."""
from html import escape

import streamlit as st

# Wikipedia colors for each quality class.
QUALITY_COLORS = {
    "Stub-Class": "#F4A3A3",
    "Start-Class": "#F7B77C",
    "C-Class": "#F2E36B",
    "B-Class": "#C3E77A",
    "GA-Class": "#7FD483",
    "A-Class": "#7FDDDD",
    "FA-Class": "#A3BDF5",
}

STYLES = """
<style>
[data-testid="stMainBlockContainer"] { max-width: 1120px; padding-top: 4rem; }

/* Welcome only redirects to the Introduction, so it is left out of the menu. */
[data-testid="stSidebarNavItems"] li:first-child { display: none; }

/* Introduction banner: the same navy as the ocean, so the photo has no edge. */
.st-key-hero { background: #0A0A32; border-radius: 6px; padding: 0 0 0 3rem; overflow: hidden; }
.st-key-hero [data-testid="stColumn"]:first-child { padding: 1.75rem 0; }
.st-key-hero h1, .st-key-hero p { color: #FFFFFF; }
.st-key-hero p { max-width: 34rem; }
.st-key-hero [data-testid="stImage"] img { border-radius: 0; }
.st-key-hero [data-testid="stPageLink"] a {
    background: #F3D9A0; border-radius: 4px; padding: 0.6rem 1.1rem;
}
.st-key-hero [data-testid="stPageLink"] a p { color: #0A0A32; font-weight: 600; }
.st-key-hero [data-testid="stPageLink"] a:hover { background: #FFE9BD; }
.st-key-hero [data-testid="stPageLink"] a:focus-visible { outline: 3px solid #FFFFFF; outline-offset: 2px; }

/* Filters */
.st-key-filters { background: #F0F3F7; border-radius: 6px; padding: 1.25rem 1.5rem 1.5rem; }
.st-key-filters [role="group"] { background: #FFFFFF; }

/* Numbers */
[data-testid="stMetric"] { border-top: 3px solid #2F6B2A; padding-top: 0.75rem; }
[data-testid="stMetricValue"] { font-family: "Libertinus Serif", Georgia, serif; font-weight: 600; }

/* Quality scale */
.quality-bar { display: flex; height: 3.5rem; border-radius: 4px; overflow: hidden; }
.quality-key { display: flex; flex-wrap: wrap; gap: 0.4rem 1.5rem; margin-top: 0.75rem; }
.quality-key span { display: inline-flex; align-items: center; gap: 0.45rem; }
.quality-key i { width: 0.9rem; height: 0.9rem; border-radius: 2px; }
.quality-steps { display: flex; gap: 3px; margin: 0.25rem 0 0.75rem; }
.quality-steps span { flex: 1; text-align: center; padding: 0.35rem 0; background: #F0F3F7; color: #5A5F78; }
.quality-steps .current { color: #17163B; font-weight: 700; }

@media (max-width: 640px) {
    .st-key-hero { padding: 0 1.25rem; }
    .st-key-hero [data-testid="stColumn"]:first-child { padding: 1rem 0 0; }
    [data-testid="stMain"] h1 { font-size: 2.1rem; }
    [data-testid="stMain"] [data-testid="stHorizontalBlock"] { gap: 1.25rem; }
}
</style>
"""


def setup_page(title):
    st.set_page_config(
        page_title=f"{title} | WikiProject Africa",
        page_icon="🌍",
        layout="wide",
        initial_sidebar_state="auto",
    )
    st.html(STYLES)


def short_name(quality):
    return quality.removesuffix("-Class")


def quality_bar(counts):
    """One bar showing how articles are split across the quality classes."""
    total = sum(counts.values())
    segments, key = "", ""
    for quality, color in QUALITY_COLORS.items():
        count = counts.get(quality, 0)
        segments += f'<div style="flex:{count};background:{color}"></div>'
        key += f'<span><i style="background:{color}"></i>{short_name(quality)} {count:,}</span>'
    label = ", ".join(f"{short_name(q)} {counts.get(q, 0) / total:.1%}" for q in QUALITY_COLORS)
    st.html(
        f'<div class="quality-bar" role="img" aria-label="{escape(label)}">{segments}</div>'
        f'<div class="quality-key">{key}</div>'
    )


def quality_steps(selected):
    """The quality scale from Stub to FA, with the selected class filled in."""
    steps = ""
    for quality, color in QUALITY_COLORS.items():
        if quality == selected:
            steps += f'<span class="current" style="background:{color}">{short_name(quality)}</span>'
        else:
            steps += f"<span>{short_name(quality)}</span>"
    st.html(f'<div class="quality-steps">{steps}</div>')
