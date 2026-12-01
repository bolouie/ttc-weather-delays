"""Build the website: run each notebook fresh and save it as an HTML page in docs/.

Usage:
    uv run python site/build.py          # build the pages in BUILD_NOW
    uv run python site/build.py 03_model # build just the named page(s)
    uv run python site/build.py --all    # build every page whose notebook exists
"""

import argparse
from pathlib import Path

import nbformat
from nbconvert import HTMLExporter
from nbconvert.preprocessors import ExecutePreprocessor, TagRemovePreprocessor

# Folders, found from this file so the script works from any directory
PROJECT_ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = PROJECT_ROOT / "notebooks"
TEMPLATES = PROJECT_ROOT / "site" / "templates"
DOCS = PROJECT_ROOT / "docs"

# The site's name, shown in the header and after each page heading in the browser tab
SITE_NAME = "Weather and TTC Subway Delays"

# Every page of the site, in reading order: notebook name -> HTML file and nav label
# (the one list of pages: the nav and the Continue links are made from it)
PAGES = {
    "00_home": {"html": "index.html", "label": "Home"},
    "01_data": {"html": "data.html", "label": "Data"},
    "02_explore": {"html": "explore.html", "label": "Explore"},
    "03_model": {"html": "predict.html", "label": "Predict"},
}

# The pages built by default while the site is being set up
BUILD_NOW = ["02_explore"]


def site_info(notebook_name: str) -> dict:
    """The nav list, the current page and the Continue link for one page, all worked out from PAGES."""
    names = list(PAGES)
    position = names.index(notebook_name)
    if position + 1 < len(names):
        next_page = PAGES[names[position + 1]]
        continue_link = {"href": next_page["html"], "text": f"Continue to {next_page['label']} →"}
    else:
        # The last page sends the reader back to the home page
        continue_link = {"href": PAGES[names[0]]["html"], "text": "Back to the start →"}
    return {
        "site_name": SITE_NAME,
        "is_home": position == 0,  # the home page's tab shows just its question
        "pages": list(PAGES.values()),
        "current": PAGES[notebook_name]["html"],
        "continue_link": continue_link,
    }


def build_page(notebook_name: str) -> None:
    """Run one notebook from the top with code hidden and save it with the ttc template."""
    notebook = nbformat.read(NOTEBOOKS / f"{notebook_name}.ipynb", as_version=4)

    # Run every cell fresh, from notebooks/ so each notebook's project_root = Path.cwd().parent still works
    ExecutePreprocessor(kernel_name="python3", timeout=None).preprocess(
        notebook, {"metadata": {"path": str(NOTEBOOKS)}}
    )

    exporter = HTMLExporter(
        template_name="ttc",
        extra_template_basedirs=[str(TEMPLATES)],
        # Hide the code and the In/Out prompts (what --no-input does on the command line)
        exclude_input=True,
        exclude_input_prompt=True,
        exclude_output_prompt=True,
        # No ¶ link after headings (headings keep their ids for linking)
        anchor_link_text="",
    )
    # Drop the output of check cells tagged "hide-output"; it runs after execution, so the cells still run
    exporter.register_preprocessor(
        TagRemovePreprocessor(remove_all_outputs_tags={"hide-output"}), enabled=True
    )

    # "site" is how the template gets the page list, the current page and the Continue link
    html, _ = exporter.from_notebook_node(
        notebook,
        resources={"metadata": {"name": notebook_name}, "site": site_info(notebook_name)},
    )
    page = DOCS / PAGES[notebook_name]["html"]
    page.write_text(html, encoding="utf-8")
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
    for notebook_name in chosen:
        if not (NOTEBOOKS / f"{notebook_name}.ipynb").exists():
            print(f"Skipped {notebook_name}.ipynb (not written yet)")
            continue
        build_page(notebook_name)


if __name__ == "__main__":
    main()
