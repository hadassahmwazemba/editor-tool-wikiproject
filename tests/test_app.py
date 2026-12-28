import streamlit as st
import pandas as pd
import zipfile
from io import TextIOWrapper

from ui import quality_steps, setup_page

setup_page("Article Improvement Tool")

# Metadata Dictionaries 
QUALITY_DESCRIPTIONS = {
    'Stub-Class': {"desc": "Very basic description; may be little more than a dictionary definition.", "edit": "Add referenced reasons for significance."},
    'Start-Class': {"desc": "Developing but incomplete; provides some content but needs much more.", "edit": "Provide reliable sources and improve organization."},
    'C-Class': {"desc": "Substantial but missing important content or contains irrelevant material.", "edit": "Close gaps in content and solve cleanup problems."},
    'B-Class': {"desc": "Mostly complete; requires work to reach GA standards.", "edit": "Check compliance with Manual of Style."},
    'GA-Class': {"desc": "Approaching professional quality; meets all 'Good Article' criteria.", "edit": "Subject expert review for remaining weak areas."},
    'A-Class': {"desc": "Essentially complete; useful to nearly all readers.", "edit": "Expert tweaking and minor style fixes."},
    'FA-Class': {"desc": "Definitive, outstanding, and professional source.", "edit": "Maintain quality as new information arises."},
    'List-Class': {"desc": "Primarily a list of links to articles in a subject area.", "edit": "Ensure logical organization and live links."}
}

IMPORTANCE_DESCRIPTIONS = {
    'Top-Class': "Must-have for a print encyclopedia; high global visibility.",
    'High-Class': "Extremely important within its specific field or region.",
    'Mid-Class': "Notable but may not be known outside its specific field.",
    'Low-Class': "Highly specific or niche in nature.",
    'Unknown-Class': "Importance has not yet been assessed.",
    'NA-Class': "Importance is not applicable for this page type."
}

# Load the data
@st.cache_data
def load_data():
    try:
        zip_filepath = "data/wikiproject_africa_monthlyviews.zip"
        csv_filename = "wikiproject_africa_monthlyviews.csv"
        with zipfile.ZipFile(zip_filepath, "r") as zf:
            with zf.open(csv_filename) as f:
                df = pd.read_csv(TextIOWrapper(f, encoding="utf-8"))
    except Exception:
        return pd.DataFrame(), [], []
    
    df['median_views'] = pd.to_numeric(df['median_views'], errors='coerce').fillna(0)
    df = df[df['median_views'] >= 1].copy()
    
    quality_order = list(QUALITY_DESCRIPTIONS.keys())
    importance_order = list(IMPORTANCE_DESCRIPTIONS.keys())
    
    df = df[df['quality'].isin(quality_order)].copy()
    df = df[df['importance'].isin(importance_order)].copy()
    df['url'] = "https://en.wikipedia.org/wiki/" + df['article'].astype(str).str.replace(' ', '_')
    
    return df, quality_order, importance_order

df, quality_order, importance_order = load_data()

# Main Dashboard 
if not df.empty:
    st.title("Article Improvement Tool", anchor=False)
    st.markdown(
        f"Find articles that many people read but that still need work. "
        f"This covers the **{len(df):,} articles** with steady monthly views."
    )

    # Filters 
    with st.container(key="filters"):
        col_quality, col_importance = st.columns(2, gap="large")
        selected_q = col_quality.selectbox("Quality class", options=quality_order, index=1)
        selected_i_list = col_importance.multiselect(
            "Importance",
            options=importance_order,
            default=["Top-Class", "High-Class"],
            help="\n".join(f"- **{name}:** {desc}" for name, desc in IMPORTANCE_DESCRIPTIONS.items())
        )

    # Selected Class Meaning
    q_info = QUALITY_DESCRIPTIONS[selected_q]
    quality_steps(selected_q)
    st.markdown(f"**{selected_q}:** {q_info['desc']}  \n**What to do:** {q_info['edit']}")
    st.space("small")

    mask = (df['quality'] == selected_q) & (df['importance'].isin(selected_i_list))
    filtered_pool = df[mask].copy()

    if not filtered_pool.empty:
        benchmark_val = filtered_pool['median_views'].median()
        final_df = filtered_pool[filtered_pool['median_views'] >= benchmark_val].sort_values(by='median_views', ascending=False)

        # Metrics
        m1, m2, m3 = st.columns(3, gap="large")
        m1.metric("Articles to improve", f"{len(final_df):,}", help="Articles with monthly views at or above the median for this selection.")
        m2.metric("Median monthly views", f"{int(benchmark_val):,}", help="The middle value for this selection. Articles below it are left out.")
        m3.metric("Highest monthly views", f"{int(final_df['median_views'].max()):,}", help="The most viewed article in this selection.")
        st.space("small")

        # Worklist
        col_heading, col_download = st.columns([3, 1], vertical_alignment="bottom")
        col_heading.subheader("Worklist", anchor=False)
        csv_data = final_df[['article', 'url', 'median_views']].to_csv(index=False).encode('utf-8')
        col_download.download_button(
            "Download as CSV",
            data=csv_data,
            file_name=f"worklist_{selected_q}.csv",
            mime='text/csv',
            icon=":material/download:",
            type="primary",
            width="stretch"
        )

        st.dataframe(
            final_df[['article', 'median_views', 'url']].round(),
            width="stretch",
            hide_index=True,
            height=500,
            column_config={
                "article": st.column_config.TextColumn("Article"),
                "median_views": st.column_config.ProgressColumn("Monthly views", format="localized", min_value=0, max_value=int(final_df['median_views'].max())),
                "url": st.column_config.LinkColumn("Wikipedia", display_text="Open article", width="small")
            }
        )
    elif not selected_i_list:
        st.info("Choose at least one importance level to see articles.")
    else:
        st.info("No articles match this selection. Try adding another importance level.")

else:
    st.error("The article data didn't load. Check that data/wikiproject_africa_monthlyviews.zip is in the project folder.")