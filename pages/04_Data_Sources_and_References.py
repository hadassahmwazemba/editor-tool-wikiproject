import streamlit as st

from ui import setup_page

setup_page("Data Sources and References")

st.title("Data sources and references", anchor=False)
st.space("small")

sources, references = st.columns(2, gap="large")

with sources:
    st.subheader("Where the data comes from", anchor=False)
    st.markdown("""
**[Wikimedia Analytics country datasets](https://analytics.wikimedia.org/published/datasets/country_project_page/)**  
Pageviews by country, used to work out median monthly views.

**[WP 1.0 article list](https://wp1.openzim.org/#/project/Africa/articles)**  
The articles in WikiProject Africa.
""")

with references:
    st.subheader("Learn more", anchor=False)
    st.markdown("""
**[WikiProject Africa](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_Africa)**  
The project's main page.

**[Wikipedia's assessment scale](https://en.wikipedia.org/wiki/Wikipedia:Content_assessment)**  
What each quality class means.

**[Introduction to editing](https://en.wikipedia.org/wiki/Help:Editing)**  
Start here if you're new to editing Wikipedia.
""")
