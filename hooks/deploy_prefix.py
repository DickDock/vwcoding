"""Deployment prefix for the fork's root-absolute paths, and the CNAME kept out of the build.

The site address is the GitHub Pages project address of the fork,
https://dickdock.github.io/vwcoding/ (mkdocs.yml, site_url), so the site lives under the
/vwcoding/ path of its host and not at the root of a domain. Several files of the site still
write their script, style, image and banner links as absolute paths from the root of the host
(/assets/js/..., /zh/). At the root of a domain those work; under /vwcoding/ every one of them
would point outside the site and answer 404.

There are two ways to repair that: change every template to a relative form, or rewrite the
built pages. This hook does the second, for the fork:

  * it touches none of the theme templates, so the en and ru tool pages (upstream files) stay
    as they are, a new tool page is covered the moment it is added, and a later upstream sync
    does not conflict over these paths;
  * the banner link stays one fixed string in every page. Material remembers a closed banner by
    a hash of the banner's content, the link included, and it keeps that state per site root
    path. A relative link would be written differently on pages of different depths
    (../zh/, ../../zh/, ...), so closing the banner on one page would not hide it on another.
    A root-absolute link plus this one prefix gives every page the same string, so the closed
    state keeps working across depths (measured 2026-11-29).

Where the prefix comes from: the path of site_url. https://dickdock.github.io/vwcoding/ gives
/vwcoding; a site at the root of a domain (http://127.0.0.1:8000/) gives no prefix at all and
nothing is rewritten. Nothing in the pages is written with the prefix, so the same files build
correctly for both. If Ethan moves the site to a domain of its own, only site_url changes.

The paths covered: href, src, poster, action, data-src and srcset attributes, and url(...) in
inline style attributes and <style> blocks. Values that are not absolute from the root (http://,
https://, //, #anchor, javascript:, mailto:, relative paths) are left alone, and so are values
that already carry the prefix, so a second pass over the same output changes nothing.

What is not a page: 404.html is a theme template, not a page; on_post_template runs the same
rewrite on it. Its theme-generated links already carry the prefix (MkDocs builds an error page
with the site_url path as base_url), and the fork's own links in hooks/templates/404.html are
written like the rest, from the root, so they get the prefix here too.

The CNAME: docs/CNAME holds the upstream custom domain, vwcoding.ru, and MkDocs copies every
file of docs_dir into the site. If it reached the published site, GitHub Pages would try to
serve the fork at vwcoding.ru. The file belongs to upstream, so it is not deleted; it is taken
out of the file collection here instead, before anything is copied, which keeps it out of the
build and out of `mkdocs serve` alike. Upstream's own deployment is unaffected: this hook is
listed in the fork's mkdocs.yml only.
"""

from __future__ import annotations

import logging
import re
from urllib.parse import urlsplit

log = logging.getLogger("mkdocs.hooks.deploy_prefix")

CNAME_SRC_URI = "CNAME"

# href/src/poster/action/data-src="..." whose value is absolute from the root of the host.
_ROOT_ATTR = re.compile(
    r"""(?P<pre>\b(?:href|src|poster|action|data-src)\s*=\s*)(?P<q>["'])(?P<val>/[^"']*)(?P=q)""",
    re.IGNORECASE,
)
# srcset="/a.png 1x, /b.png 2x": every candidate URL is handled on its own.
_ROOT_SRCSET = re.compile(
    r"""(?P<pre>\bsrcset\s*=\s*)(?P<q>["'])(?P<val>[^"']*)(?P=q)""", re.IGNORECASE
)
# url(/a.css) in a style attribute or a <style> block.
_ROOT_URL = re.compile(
    r"""(?P<pre>url\(\s*)(?P<q>["']?)(?P<val>/[^"')]*)(?P=q)(?P<post>\s*\))""",
    re.IGNORECASE,
)


def _site_path(config) -> str:
    """The path the site is served under: '' at the root of a domain, '/vwcoding' otherwise."""
    return urlsplit(config.site_url or "/").path.rstrip("/")


def _prefix_value(value: str, prefix: str) -> str:
    # Only a single leading slash is a path from the root: //host/... is another site,
    # #anchor and javascript:/mailto:/data: are not paths, and an already prefixed value is
    # left as it is so that the rewrite can run twice on the same output.
    if not value.startswith("/") or value.startswith("//"):
        return value
    if prefix and (value == prefix or value.startswith(prefix + "/")):
        return value
    return prefix + value


def _rewrite(markup: str, prefix: str) -> str:
    if not prefix:
        return markup

    def attr(match: re.Match) -> str:
        return f"{match.group('pre')}{match.group('q')}{_prefix_value(match.group('val'), prefix)}{match.group('q')}"

    def srcset(match: re.Match) -> str:
        candidates = []
        for candidate in match.group("val").split(","):
            url, _, descriptor = candidate.strip().partition(" ")
            if url:
                candidate = _prefix_value(url, prefix) + (f" {descriptor}" if descriptor else "")
                candidates.append(candidate)
        return f"{match.group('pre')}{match.group('q')}{', '.join(candidates)}{match.group('q')}"

    markup = _ROOT_ATTR.sub(attr, markup)
    markup = _ROOT_SRCSET.sub(srcset, markup)
    markup = _ROOT_URL.sub(
        lambda m: f"{m.group('pre')}{m.group('q')}{_prefix_value(m.group('val'), prefix)}{m.group('q')}{m.group('post')}",
        markup,
    )
    return markup


def on_files(files, *, config):
    # Runs before the i18n plugin rebuilds the other languages (it asks for its own on_files
    # last), so every language build starts without the file.
    for file in list(files):
        if file.src_uri == CNAME_SRC_URI:
            files.remove(file)
            log.debug(f"Excluded {CNAME_SRC_URI} from the build (the fork has no custom domain)")
    return files


def on_post_page(output, *, page, config):
    return _rewrite(output, _site_path(config))


def on_post_template(output, *, template_name, config):
    return _rewrite(output, _site_path(config))
