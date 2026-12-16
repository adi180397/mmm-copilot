
import re
import csv
import time
import requests

from pathlib import Path
from urllib.parse import urlparse

# Project directory
ROOT = Path(__file__).resolve().parents[1]

OUTPUT_DIR = (
    ROOT / "data" / "knowledge_base" / "google_meridian"
)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Official Google Meridian documentation map
MAP_URL = (
    "https://raw.githubusercontent.com/google/meridian/"
    "main/skills/meridian_doc_consultant/"
    "references/documentation_map.md"
)

session = requests.Session()
session.headers.update({
    "User-Agent": "MMM-Copilot-Documentation-Downloader/1.0"
})


def download_documentation_map():

    response = session.get(MAP_URL, timeout=30)
    response.raise_for_status()

    content = response.text

    map_path = OUTPUT_DIR / "documentation_map.md"
    map_path.write_text(content, encoding="utf-8")

    print("Documentation map downloaded.")

    return content


def extract_urls(content):

    pattern = (
        r"https://developers\.google\.com/meridian/"
        r"(?:docs|geox)/[A-Za-z0-9_/-]+"
    )

    urls = sorted(set(re.findall(pattern, content)))

    return urls


def get_filename(url):

    path = urlparse(url).path.rstrip("/")

    return path.split("/")[-1] + ".md"


def download_document(url):

    markdown_url = url.rstrip("/") + ".md.txt"

    try:
        response = session.get(markdown_url, timeout=30)
        response.raise_for_status()

        content = response.text

        if not content.strip():
            raise ValueError("Empty document")

        if "<html" in content[:1000].lower():
            raise ValueError("HTML received instead of Markdown")

        filename = get_filename(url)

        # Preserve documentation section in folder structure
        path_parts = urlparse(url).path.split("/")

        section_index = path_parts.index(
            "docs" if "docs" in path_parts else "geox"
        )

        section = path_parts[section_index + 1]

        folder = OUTPUT_DIR / section
        folder.mkdir(parents=True, exist_ok=True)

        file_path = folder / filename

        file_path.write_text(content, encoding="utf-8")

        print(f"[SUCCESS] {filename}")

        return {
            "source_url": url,
            "local_file": str(file_path.relative_to(ROOT)),
            "status": "success"
        }

    except Exception as e:

        print(f"[FAILED] {url}: {e}")

        return {
            "source_url": url,
            "local_file": "",
            "status": str(e)
        }


def main():

    print("\nStarting Google Meridian documentation download...\n")

    documentation_map = download_documentation_map()

    urls = extract_urls(documentation_map)

    print(f"\nTotal documentation URLs found: {len(urls)}\n")

    results = []

    for index, url in enumerate(urls, start=1):

        print(f"Downloading {index}/{len(urls)}")

        result = download_document(url)
        results.append(result)

        time.sleep(0.2)

    # Save download report
    manifest_path = OUTPUT_DIR / "manifest.csv"

    with open(
        manifest_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "source_url",
                "local_file",
                "status"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    successful = sum(
        item["status"] == "success"
        for item in results
    )

    print("\nDownload completed!")
    print(f"Total documents: {len(urls)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(urls) - successful}")
    print(f"Saved location: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
