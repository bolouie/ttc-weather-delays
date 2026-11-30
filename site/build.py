"""Build the website: run each notebook fresh and save it as an HTML page in docs/.

Usage:
    uv run python site/build.py          # build the pages in BUILD_NOW
    uv run python site/build.py 03_model # build just the named page(s)
    uv run python site/build.py --all    # build every page whose notebook exists
"""

import argparse
import subprocess
import sys
from pathlib import Path

# Folders, found from this file so the script works from any directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = PROJECT_ROOT / "notebooks"
TEMPLATES = PROJECT_ROOT / "site" / "templates"
DOCS = PROJECT_ROOT / "docs"

# Every page of the site, in reading order: notebook name -> HTML file name
PAGES = {
    "00_home": "index.html",
    "01_data": "data.html",
    "02_explore": "explore.html",
    "03_model": "model.html",
}

# The pages built by default while the site is being set up
BUILD_NOW = ["02_explore"]


def build_page(notebook_name: str, html_name: str) -> None:
    """Run one notebook from the top with code hidden and save it with the ttc template."""
    command = [
        sys.executable, "-m", "jupyter", "nbconvert",
        "--to", "html",
        "--execute",
        "--no-input",
        "--template", "ttc",
        f"--TemplateExporter.extra_template_basedirs={TEMPLATES}",
        "--ExecutePreprocessor.kernel_name=python3",
        # No ¶ link after headings (headings keep their ids for linking)
        "--HTMLExporter.anchor_link_text=",
        # Drop the output of check cells tagged "hide-output"; added as an extra step so it runs after execution
        "--TagRemovePreprocessor.remove_all_outputs_tags=hide-output",
        "--HTMLExporter.preprocessors=nbconvert.preprocessors.TagRemovePreprocessor",
        "--output-dir", str(DOCS),
        "--output", html_name,
        f"{notebook_name}.ipynb",
    ]
    # Run from notebooks/ so each notebook's project_root = Path.cwd().parent still works
    subprocess.run(command, cwd=NOTEBOOKS, check=True)
    page = DOCS / html_name
    print(f"Built {page.relative_to(PROJECT_ROOT)} ({page.stat().st_size / 1024:,.0f} KB)")


def main() -> None:
    """Pick which pages to build, skip notebooks that don't exist yet, and build the rest."""
    parser = argparse.ArgumentParser(description="Build the site's HTML pages into docs/.")
    parser.add_argument("pages", nargs="*", help="notebook names to build, e.g. 03_model (default: BUILD_NOW)")
    parser.add_argument("--all", action="store_true", help="build every page, not just BUILD_NOW")
    args = parser.parse_args()

    # Stop early with a clear message if a page name isn't in PAGES
    unknown = [name for name in args.pages if name not in PAGES]
    if unknown:
        parser.error(f"unknown page(s) {unknown}; choose from {list(PAGES)}")

    DOCS.mkdir(exist_ok=True)
    chosen = list(PAGES) if args.all else (args.pages or BUILD_NOW)
    wanted = {name: PAGES[name] for name in chosen}
    for notebook_name, html_name in wanted.items():
        if not (NOTEBOOKS / f"{notebook_name}.ipynb").exists():
            print(f"Skipped {notebook_name}.ipynb (not written yet)")
            continue
        build_page(notebook_name, html_name)


if __name__ == "__main__":
    main()
