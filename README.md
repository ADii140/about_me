# About Me — static site

Jinja2 template + Python build, output ready for GitHub Pages. A personal page,
not a resume: an intro, a longer story, things you like, what you're into
lately, and how to reach you.

```text
content.yml              all the copy — edit this, not the template
templates/about.html     the Jinja2 template for the home page
templates/_theme.html    the shared styling and theme script, included by every page
templates/policy.html    the template for standalone documents (privacy policies)
pages/*.yml              standalone documents, one file per document, one entry per language
releases/*.yml           the app release a download page offers; written by the app's CI, not by hand
static/styles.css        Nocturne design tokens (type, spacing, radii)
build.py                 renders content.yml -> docs/index.html, pages/*.yml -> docs/<path>/
.github/workflows/       CI: rebuilds docs/ on every PR to main
```

## Build

```bash
pip install -r requirements.txt
python build.py
```

Output lands in `docs/` (`index.html`, `static/`, `.nojekyll`).

## Publish

Commit `docs/` and set GitHub Pages to **Deploy from a branch → main → /docs**.

Every PR into `main` that touches `content.yml`, `articles.yml`, `pages/`, `releases/`, `templates/`, `static/`, `build.py`, or
`requirements.txt` runs [`.github/workflows/build-site.yml`](.github/workflows/build-site.yml),
which re-renders the site and pushes the updated `docs/` straight onto the PR branch. So in
practice: edit `content.yml`, open a PR, review the generated diff, merge — that merge is what
publishes.

If the site lives at `username.github.io/repo-name`, set `base_url: "/repo-name/"` in
`content.yml` so `static/styles.css` resolves.

## Standalone pages

`pages/*.yml` holds documents that live at their own URL and are not linked from the home
page, such as app privacy policies (the download page is the exception: it is linked from the projects panel). Each file has `site_url`, `updated` and a list of `pages`,
one per language; each page sets its `lang`, `path` (relative to the site root, ending in `/`),
`label` (shown in the language switch), and its copy: `app` (the app's name, used in the
`<title>`), `title`, `description`, `kicker`,
`headline`, `lede`, `updated_label`, `home_label`, optional `theme_label` (the theme button's
accessible name) and `sections` (`id`, `label`, `heading`,
`body`: paragraphs, or `{list: [...]}` for a bulleted list; inline HTML is allowed).

| URL | Source |
| --- | --- |
| <https://me.devoops.pl/simply-car-garage/privacy/> (EN) and [`/pl/`](https://me.devoops.pl/simply-car-garage/privacy/pl/) (PL) | `pages/simply-car-garage-privacy.yml` |
| <https://me.devoops.pl/simply-car-garage/download/> (EN) and [`/pl/`](https://me.devoops.pl/simply-car-garage/download/pl/) (PL) | `pages/simply-car-garage-download.yml` + `releases/simply-car-garage.yml` |

The privacy URLs are in the Simply Car Garage Play listing and the app, and the download link is
shared by hand: never change a `path`.

## Download pages

A `pages/*.yml` file with `release_file` is a download page: the same template adds a
download band (button, version, release date, size, SHA-256) before the sections, labelled
by the page's `download` copy (`label`, `heading`, `button`, `version_label`,
`released_label`, `size_label`, `note`, `pending`). `noindex: true` keeps a page out of
search engines. The release file holds `version`, `released`, `apk_url`, `sha256` and
`size_bytes`; while `version` is empty the band shows `pending` instead. Once `version` is set, `build.py` checks every field and fails the build on a bad one, so a broken release PR can't be merged green. The page's "Updated" date is the newer of the release date and the file's `updated`.

`releases/simply-car-garage.yml` is written by car_helper's CI on every release: its
`download-page` job uploads the signed APK as a release asset of this repo (tag
`scg-vX.Y.Z`, as `simply-car-garage-X.Y.Z.apk` and as `simply-car-garage.apk`), then opens a
PR here that rewrites the file; this repo's build then renders the page into that PR, and
merging it publishes the new version. The APK never goes into git. The fixed-name asset
makes <https://github.com/ADii140/about_me/releases/latest/download/simply-car-garage.apk>
always the newest APK, as long as every release in this repo is an app release.

## Template contract

| Variable | Shape |
| --- | --- |
| `site` | `title`, `description`, `lang`, `handle`, `footer_note` |
| `panels` | list of 5 labels for the section indicator, in panel order (hello, work, projects, writing, about); the section ids are fixed in the template |
| `me` | `name`, `kicker`, `headline`, `lede`, `scroll_cue`, `tags` (list of floating tags on the Hello panel) |
| `work` | `kicker`, `statement`, `points` (list of short strings) |
| `projects` | `heading`, `hint`, `label` (accessible name of the row), `items` (list of `{name, status, state, text, href, image, alt}`; `state` is `live` or `wip`; no `href` = no link; `image` is a file in `static/img/`, shown 16:10, with `alt` as its text; no `image` = empty placeholder), `more` (`{label, href}` end card) |
| `writing` | `kicker`, `read_label`, `earlier_label`; the articles come from `articles.yml` (`medium`) |
| `about` | `bio`, `likes` (list of strings), `links` (list of `{icon, label, href}`; `icon` is `email`, `github`, `linkedin` or `medium`, defined in `templates/about.html`), `footer` (copy after the year) |
| `base_url` | top-level key in `content.yml`, default `""` (see Publish) |

The Projects panel, the Writing panel and the social icons each render only what is listed, so drop an item by removing it from its list.
The footer year is set client-side via a small inline script, so it's always current
without a rebuild.

## Image credits

Project images are 880×550 WebP files in `static/img/`.

| File | Source |
| --- | --- |
| `plan-visualizer.webp` | own screenshot of <https://plan.devoops.pl> with its built-in sample plan |
| `simply-car-garage.webp` | [Chad Kirchoff on Unsplash](https://unsplash.com/photos/gray-and-black-engine-xe-e69j6-Ds), [Unsplash License](https://unsplash.com/license), cropped |
| `repo-factory.webp` | [Lilian Do Khac on Unsplash](https://unsplash.com/photos/car-assembly-line-with-robotic-arms-and-car-body-RWwaf60fw0w), [Unsplash License](https://unsplash.com/license), cropped |
