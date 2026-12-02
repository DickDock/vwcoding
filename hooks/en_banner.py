"""English banner for the English pages.

hooks/templates/main.en.html is the fork's copy of the theme's main.en.html: the same page, with
the announcement bar in English (config.extra.hot_news_title_en) and its link pointing at /en/,
the English home page of the site being read, instead of https://vwcoding.ru, the upstream site
(changed 2026-12-02, commit be8fd88).

Only 12 of the English pages were using it, the ones whose front matter names
`template: ./main.en.html`. A page is rendered with the template named in its front matter and
with main.html when it names none, so the other 89 English pages were built with main.html,
whose banner text is the Russian one and whose link is /. main.html and the *.en.md files are
upstream's, so neither is edited for this: like hooks/zh_banner.py does for Chinese, this hook
sets the key, and the banner is English on all English pages and on the pages added later,
without a template line in each file.

How the English pages are told apart: mkdocs-static-i18n marks every file with its language,
file.locale, taken from the name suffix, when it collects the files of a language build, and it
builds the languages from separate files and pages. So only the pages built from *.en.md are
matched. A page of the English section that has no English file yet would be built from the
Russian file and carry locale "ru", so it would keep main.html and the Russian banner: the
English banner is for English text, and that page has none. (No such page exists at the moment:
every page of the en build comes from an *.en.md file.) A template written in a page's front
matter still wins; the 12 pages that name main.en.html name the same file this hook would set.
404.html is not a page and is not touched here.
"""

EN_TEMPLATE = "main.en.html"


def on_page_markdown(markdown, *, page, config, files):
    # MkDocs reads the template from page.meta when it builds the page, which is after this
    # event and before on_page_context runs: set there, it would come too late.
    if getattr(page.file, "locale", None) == "en" and "template" not in page.meta:
        page.meta["template"] = EN_TEMPLATE
    return markdown
