"""Put the fork's own theme templates ahead of the theme's, without editing the theme files.

The fork needs one template of its own: a 404 page in Chinese that links back to the three
home pages (hooks/templates/404.html). The theme's 404 page is overrides/404.html, an upstream
file with the Russian text and a link to https://vwcoding.ru; editing it would conflict with
every later upstream sync. MkDocs resolves a template by searching the theme's directories in
order, so this hook puts hooks/templates first: the fork's 404.html is found there, upstream's
copy is never read, and the file itself stays as upstream wrote it (upstream's own build,
without this hook, keeps using it).

Only templates that the fork actually provides are affected: for every other name the search
falls through to the theme's directories unchanged.

The directory is added on every on_config because mkdocs-static-i18n builds each language by
running the build again on the same config object; the check for an existing entry keeps the
list from growing.
"""

from __future__ import annotations

import os

TEMPLATE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "templates")


def on_config(config):
    if TEMPLATE_DIR not in config.theme.dirs:
        config.theme.dirs.insert(0, TEMPLATE_DIR)
    return config
