# WikiProject Africa: Editorial Prioritization Tool
 
[![Tests](https://github.com/hadassahmwazemba/editor-tool-wikiproject/actions/workflows/tests.yml/badge.svg)](https://github.com/hadassahmwazemba/editor-tool-wikiproject/actions/workflows/tests.yml)
 
A Streamlit app that helps Wikipedia editors decide which African articles to improve or translate next, based on what people actually read.
 
**[Open the live app](https://editor-tool-wikiprojectafrica.streamlit.app/)**
 
By Hadassah Mwazemba, advised by Professor Eni Mustafaraj
 
## Why it matters
 
Of the 107,893 [WikiProject Africa](https://en.wikipedia.org/wiki/Wikipedia:WikiProject_Africa) articles in this dataset rated from Stub to Featured Article, **89% are still a Stub or Start**, the two lowest ratings. Editors have limited time, so this tool points them to the articles where their work will reach the most readers.
 
## What it does
 
**Article Improvement Tool:** choose a quality class and importance level to see the articles with monthly views at or above the median for that group. You can download the list as a CSV.
 
**Translation Tool:** choose a country and a local language to see which articles people there read in other languages, ranked by views. Articles that already exist in the chosen language are left out. For Kenya and Swahili, this cuts the list from 1,952 articles to 1,138.
 
## How it works
 
1. **Improvement:** the app filters articles by quality and importance, finds the group's median monthly views, and keeps the articles at or above it.
2. **Translation:** the app adds up views for each article and source language in a country, then checks which language editions of Wikipedia already have the article.
 
## Data
 
| Source | Used for |
|---|---|
| [Wikimedia Analytics country datasets](https://analytics.wikimedia.org/published/datasets/country_project_page/) | Pageviews by country, February 2023 to December 2025 |
| [WP 1.0 article list](https://wp1.openzim.org/#/project/Africa/articles) | WikiProject Africa articles with their quality and importance ratings |
 
The app includes 116,616 WikiProject Africa entries and more than 430,000 pageview records from 51 African countries and territories.
 
## Limitations
 
- **Only languages with their own Wikipedia can be recommended.** Languages without one in the data, such as Taita, don't appear at all.
- **Local languages were chosen by hand.** The list in `data/country_languages.json` doesn't cover every language spoken in each country. Corrections are welcome.
- **The Improvement Tool covers 2,953 articles.** Articles with median monthly views below 1 are left out.
- **The data is a snapshot.** An article may have been translated or re-rated since it was collected.
 
## Run it locally
 
You need Python 3.12 or 3.13.
 
```bash
git clone https://github.com/hadassahmwazemba/editor-tool-wikiproject.git
cd editor-tool-wikiproject
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run Welcome.py
```
 
On Windows, activate the environment with `.venv\Scripts\Activate.ps1` instead.
 
## Run the tests
 
```bash
python -m pip install -r requirements-dev.txt
python -m pytest
```
 
The tests cover the data logic and load every page of the app. GitHub Actions runs them on each pull request and each push to `main`.
 
## Project structure
 
```
├── Welcome.py               Opens the Introduction page
├── pages/                   The four pages of the app
├── translation_utils.py     Data logic for the Translation Tool
├── ui.py                    Shared styles and the quality scale
├── data/                    Pageviews, article ratings and language lists
├── tests/                   Automated tests
├── .streamlit/config.toml   Colors and fonts
└── .github/workflows/       Runs the tests on GitHub
```
 
## Built with
 
Python, pandas, Streamlit, pytest and GitHub Actions
 
