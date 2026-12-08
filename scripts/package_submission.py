"""Build the course submission folder (and optional zip) from the repository.

Owner: M1/M5 packaging helper. The generated ``Submission/`` directory is
gitignored; only this script is committed.
"""

from __future__ import annotations

import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUBMISSION_ROOT = ROOT / "Submission"
STUDENT_IDS = "24127052_24127345_24127342_24127201_24127346"
DEST = SUBMISSION_ROOT / STUDENT_IDS
URL_PLACEHOLDERS = ("example.com/replace-with-public-video-url", "PASTE_VIDEO_ID")


def read_url(path: Path) -> str:
    """Return the first non-comment URL-like line, or raise."""
    lines = [
        line.strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    if not lines:
        raise ValueError(f"{path} has no URL line")
    url = lines[-1]
    if not re.match(r"^https?://", url):
        raise ValueError(f"{path} does not contain an http(s) URL: {url}")
    return url


def is_placeholder(url: str) -> bool:
    return any(token in url for token in URL_PLACEHOLDERS)


def copy_tree(src: Path, dst: Path, ignore_names: tuple[str, ...]) -> None:
    ignore = shutil.ignore_patterns(*ignore_names)
    shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)


def write_submission_readme(dest: Path, url: str) -> None:
    (dest / "README_SUBMISSION.md").write_text(
        f"""# Submission package

- Student IDs: `{STUDENT_IDS}`
- Public video URL: `{url}`
- Required hashtags: `#fithcmus #machinelearning #ai #ml`

## Contents

- `Source/` — reproduction code, tests, results, `Source/requirements.txt`
- `Manim/` — scenes, scripts, scene data, audio, subtitles, README
- `Report.pdf` and `Report/` — compiled report and Typst source
- `requirements.txt` — pinned `Source` dependencies for `pip install -r requirements.txt`
- `scripts/compat.py` — plain-Python (`pip`) compatibility runner
- `url.txt` — public video URL (one line)
- `README.md` — repository overview

## Quickstart with `pip`

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e Source --no-deps
pytest Source/tests
python Source/experiments/01_effectiveness.py
```

Or using the compatibility helper:

```bash
python scripts/compat.py install-source --dev
python scripts/compat.py test
python scripts/compat.py exp all
```

## Before zipping

1. Confirm `url.txt` holds the final public URL.
2. Check the URL opens in a private/incognito window.
3. Ensure hashtags are present on the upload.
4. Rebuild the zip with:

```bash
python scripts/package_submission.py --zip
```
""",
        encoding="utf-8",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--allow-placeholder",
        action="store_true",
        help="Create the folder even when url.txt still contains the template URL.",
    )
    parser.add_argument(
        "--zip",
        action="store_true",
        help="Create Submission/<student-ids>.zip after building the folder.",
    )
    args = parser.parse_args()

    root_url = read_url(ROOT / "url.txt")
    dest_url_path = DEST / "url.txt"
    if dest_url_path.is_file():
        try:
            dest_url = read_url(dest_url_path)
        except ValueError:
            dest_url = root_url
    else:
        dest_url = root_url

    if is_placeholder(dest_url):
        dest_url = root_url
    if is_placeholder(dest_url) and not args.allow_placeholder:
        raise SystemExit(
            "url.txt still contains a placeholder. Paste the public video URL "
            "first, or use --allow-placeholder to create the folder now."
        )

    SUBMISSION_ROOT.mkdir(parents=True, exist_ok=True)
    DEST.mkdir(parents=True, exist_ok=True)

    copy_tree(
        ROOT / "Source",
        DEST / "Source",
        ("__pycache__", ".pytest_cache", "*.pyc"),
    )
    copy_tree(
        ROOT / "Manim",
        DEST / "Manim",
        ("media", "__pycache__", ".pytest_cache", "*.pyc", "*.wav"),
    )
    copy_tree(
        ROOT / "Report",
        DEST / "Report",
        ("__pycache__", "*.pdf", "*.aux", "*.log"),
    )
    report_pdf = ROOT / "Report" / "Report.pdf"
    if report_pdf.is_file():
        shutil.copy2(report_pdf, DEST / "Report.pdf")
    shutil.copy2(ROOT / "README.md", DEST / "README.md")
    req_src = ROOT / "requirements.txt"
    if not req_src.is_file():
        req_src = ROOT / "Source" / "requirements.txt"
    shutil.copy2(req_src, DEST / "requirements.txt")
    (DEST / "scripts").mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / "scripts" / "compat.py", DEST / "scripts" / "compat.py")
    (DEST / "url.txt").write_text(dest_url + "\n", encoding="utf-8")
    write_submission_readme(DEST, dest_url)

    print(f"submission folder: {DEST}")
    print(f"url.txt: {dest_url}")

    if args.zip:
        if is_placeholder(dest_url):
            raise SystemExit("Refusing to zip a placeholder URL.")
        archive = shutil.make_archive(str(SUBMISSION_ROOT / STUDENT_IDS), "zip", DEST)
        print(f"submission zip: {archive}")


if __name__ == "__main__":
    main()
