"""Chinese banner for the Chinese pages.

overrides/main.zh.html is the fork's copy of the theme's main.html: the same page, with the
announcement bar in Chinese. No page was using it: a page is rendered with the template named
in its front matter (template:) and with main.html when it names none, and no Chinese page
names one, so their banner was the Russian one.

The two templates are not the same file with another line of text. Besides the banner text
(config.extra.hot_news_title_zh), the banner's link differs: main.html and main.en.html link to
https://vwcoding.ru, the upstream site, while main.zh.html links to /zh/, the Chinese home page
of the site being read (changed 2026-11-29, commit dcd4f8f). The other differences are only in
which text that link sits around.

This hook sets the key for every page built from a *.zh.md file, so the banner is Chinese on
all of them and on the pages added later, without a template line in each file.

How the Chinese pages are told apart: mkdocs-static-i18n marks every file with its language,
file.locale, taken from the name suffix, when it collects the files of a language build, and
it builds the languages from separate files and pages. So only the pages built from *.zh.md
are matched: the Russian pages keep main.html; the English pages get their banner from
hooks/en_banner.py in the same way; and a page of the Chinese section that has no Chinese file
yet (it is built from the Russian file) keeps main.html too. A template written in a page's
front matter still wins. 404.html is not a page; the fork's own 404 (hooks/templates/404.html,
put in place by hooks/fork_theme.py) writes its own banner, and this hook does not touch it.
"""

ZH_TEMPLATE = "main.zh.html"


def on_page_markdown(markdown, *, page, config, files):
    # MkDocs reads the template from page.meta when it builds the page, which is after this
    # event and before on_page_context runs: set there, it would come too late.
    if getattr(page.file, "locale", None) == "zh" and "template" not in page.meta:
        page.meta["template"] = ZH_TEMPLATE
    return markdown
