#!/usr/bin/env python3
"""Render templates/about.html with content.yml into docs/ for GitHub Pages."""

import yaml, os, re, shutil, filecmp, sys, logging, glob
from jinja2 import Environment, FileSystemLoader

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s", stream=sys.stdout)
logger = logging.getLogger(__name__)

def main():
    """Render templates/about.html with content.yml into docs/ for GitHub Pages."""
    html = prepare_html(content_file_names=["content.yml", "articles.yml"])
    logger.info("Prepared HTML from content.yml and templates/about.html")

    prepare_docs()
    build_pages(html)
    build_policy_pages(content_file_names=["content.yml"], page_files=sorted(glob.glob("pages/*.yml")))

def prepare_html(content_file_names):
    """Render templates/about.html with content.yml into docs/ for GitHub Pages."""
    content = {}
    
    for content_file_name in content_file_names:
        with open(content_file_name, "r") as f:
            content.update(yaml.safe_load(f))

    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("about.html")
    html = template.render(**content)
    return html

def prepare_docs():
    """Prepare docs/ for GitHub Pages."""
    logger.info("Preparing docs/ for GitHub Pages")
    os.makedirs("docs", exist_ok=True)
    os.makedirs("docs/static", exist_ok=True)
    open("docs/.nojekyll", "w").close()
    logger.info("Prepared docs/ directory.")

def sync_static(dcmp):
    """Sync static files to docs/static/ for GitHub Pages."""
    logger.info("Syncing static files to docs/static/")
    for name in dcmp.left_only:
        src_path = os.path.join(dcmp.left, name)
        dst_path = os.path.join(dcmp.right, name)
        if os.path.isdir(src_path):
            logger.info(f"Copying directory {src_path} to {dst_path}")
            shutil.copytree(src_path, dst_path)
        else:
            logger.info(f"Copying file {src_path} to {dst_path}")
            shutil.copy2(src_path, dst_path)

    for name in dcmp.common_files:
        src_path = os.path.join(dcmp.left, name)
        dst_path = os.path.join(dcmp.right, name)
        if not filecmp.cmp(src_path, dst_path, shallow=False):
            logger.info(f"Updating file {src_path} to {dst_path}")
            shutil.copy2(src_path, dst_path)

    for name in dcmp.right_only:
        dst_path = os.path.join(dcmp.right, name)
        if os.path.isdir(dst_path):
            logger.info(f"Removing directory {dst_path}")
            shutil.rmtree(dst_path)
        else:
            logger.info(f"Removing file {dst_path}")
            os.remove(dst_path)

    for sub_dcmp in dcmp.subdirs.values():
        logger.info(f"Recursing into subdirectory {sub_dcmp.left} and {sub_dcmp.right}")
        sync_static(sub_dcmp)


def build_pages(html):
    """Build pages for GitHub Pages."""
    with open("docs/index.html", "w") as f:
        f.write(html)
    
    sync_static(filecmp.dircmp("static", "docs/static"))

def build_policy_pages(content_file_names, page_files):
    """Render each entry of every pages/*.yml with templates/policy.html to docs/<path>index.html.

    A file holds one document in several languages; each language links to the others.
    """
    site = {}
    for content_file_name in content_file_names:
        with open(content_file_name, "r") as f:
            site.update(yaml.safe_load(f))

    env = Environment(loader=FileSystemLoader("templates"))
    template = env.get_template("policy.html")
    for page_file in page_files:
        with open(page_file, "r") as f:
            doc = yaml.safe_load(f)
        # A download page names a data file with the release it offers (written by the app's CI).
        download = bool(doc.get("release_file"))
        release = load_release(doc["release_file"]) if download else None
        # Both are ISO dates: show whichever changed last, the release or the copy.
        updated = max(str(release["released"]), str(doc["updated"])) if release else str(doc["updated"])
        alternates = [{"lang": p["lang"], "label": p["label"], "path": p["path"]} for p in doc["pages"]]
        for page in doc["pages"]:
            path = page["path"].strip("/")
            # Relative, so the pages work on the custom domain and on username.github.io/repo-name alike.
            base_url = "../" * (path.count("/") + 1)
            html = template.render(
                site=site["site"], me=site.get("me", {}), site_url=doc["site_url"], base_url=base_url,
                page={**page, "updated": updated, "alternates": alternates},
                noindex=doc.get("noindex", False), download=download, release=release,
            )
            out_dir = os.path.join("docs", path)
            os.makedirs(out_dir, exist_ok=True)
            with open(os.path.join(out_dir, "index.html"), "w") as f:
                f.write(html)
            logger.info(f"Rendered {page_file} ({page['lang']}) to {out_dir}/index.html")

def load_release(release_file):
    """Read a download page's release file; None while its `version` is empty.

    car_helper's CI writes this file, so a release PR with a broken one fails the build
    here instead of publishing a broken Download button.
    """
    with open(release_file, "r") as f:
        release = yaml.safe_load(f) or {}
    if not release.get("version"):
        return None
    problems = []
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(release["version"])):
        problems.append(f"version {release['version']!r} is not MAJOR.MINOR.PATCH")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(release.get("released", ""))):
        problems.append("released is not a YYYY-MM-DD date")
    if not str(release.get("apk_url", "")).startswith("https://"):
        problems.append("apk_url is not an https:// URL")
    if not re.fullmatch(r"[0-9a-f]{64}", str(release.get("sha256", ""))):
        problems.append("sha256 is not 64 lowercase hex digits")
    if not isinstance(release.get("size_bytes"), int) or release["size_bytes"] <= 0:
        problems.append("size_bytes is not a positive integer")
    if problems:
        sys.exit(f"{release_file}: " + "; ".join(problems))
    return release

if __name__ == "__main__":
    main()