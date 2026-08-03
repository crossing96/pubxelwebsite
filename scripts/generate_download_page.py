#!/usr/bin/env python3
"""Generate Hugo download pages from a Pub-Xel GitHub release / CHANGELOG.

Stable installer asset name (required for auto links):
  Pub-Xel_Installer.exe

Usage:
  python scripts/generate_download_page.py --tag v1.0.3
  python scripts/generate_download_page.py --tag v1.0.3 --changelog-path ../Pub-Xel/CHANGELOG.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

REPO = "crossing96/Pub-Xel"
INSTALLER_ASSET = "Pub-Xel_Installer.exe"
ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD_DIR = ROOT / "content" / "download"


def http_get(url: str, token: str | None = None) -> str:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "pubxel-website-download-page-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as resp:
        return resp.read().decode("utf-8")


def normalize_tag(tag: str) -> tuple[str, str]:
    tag = tag.strip()
    if not tag.startswith("v"):
        tag = f"v{tag}"
    version = tag[1:]
    if not re.fullmatch(r"\d+\.\d+\.\d+([.-].+)?", version):
        raise SystemExit(f"Unsupported tag/version: {tag}")
    return tag, version


def extract_changelog_section(changelog: str, version: str) -> tuple[str, str | None]:
    """Return (notes markdown, date YYYY-MM-DD or None) for ## [version]."""
    lines = changelog.splitlines()
    header_re = re.compile(rf"^## \[{re.escape(version)}\](?:\s*[—–-]\s*(\d{{4}}-\d{{2}}-\d{{2}}))?")
    start = None
    section_date = None
    for i, line in enumerate(lines):
        m = header_re.match(line.strip())
        if m:
            start = i + 1
            section_date = m.group(1)
            break
    if start is None:
        raise SystemExit(f"No CHANGELOG section found for [{version}]")

    end = len(lines)
    for j in range(start, len(lines)):
        if lines[j].startswith("## [") and j > start:
            end = j
            break

    body_lines = lines[start:end]
    while body_lines and not body_lines[0].strip():
        body_lines.pop(0)
    while body_lines and not body_lines[-1].strip():
        body_lines.pop()

    # Drop trailing compare links block if it snuck in
    notes = "\n".join(body_lines).strip()
    if not notes:
        raise SystemExit(f"CHANGELOG section for [{version}] is empty")
    return notes, section_date


def fetch_changelog(tag: str, token: str | None, local_path: Path | None) -> str:
    if local_path:
        return local_path.read_text(encoding="utf-8")
    url = f"https://raw.githubusercontent.com/{REPO}/{tag}/CHANGELOG.md"
    try:
        return http_get(url, token)
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Failed to fetch CHANGELOG.md at {tag}: HTTP {e.code}") from e


def fetch_release_meta(tag: str, token: str | None) -> dict:
    url = f"https://api.github.com/repos/{REPO}/releases/tags/{tag}"
    try:
        return json.loads(http_get(url, token))
    except urllib.error.HTTPError:
        return {}


def release_date_iso(meta: dict, changelog_date: str | None) -> str:
    if changelog_date:
        return changelog_date
    published = meta.get("published_at") or meta.get("created_at")
    if published:
        return published[:10]
    return date.today().isoformat()


def site_notes(changelog_notes: str) -> str:
    """Lightly adapt Keep a Changelog headings to the site tone."""
    text = changelog_notes
    text = re.sub(r"^### Added\s*$", "Features:", text, flags=re.M)
    text = re.sub(r"^### Fixed\s*$", "Bug fixes:", text, flags=re.M)
    text = re.sub(r"^### Changed\s*$", "Changes:", text, flags=re.M)
    text = re.sub(r"^### Removed\s*$", "Removed:", text, flags=re.M)
    text = re.sub(r"^### Deprecated\s*$", "Deprecated:", text, flags=re.M)
    text = re.sub(r"^### Security\s*$", "Security:", text, flags=re.M)
    return text.strip()


def version_page(tag: str, version: str, notes: str, page_date: str) -> str:
    installer = (
        f"https://github.com/{REPO}/releases/download/{tag}/{INSTALLER_ASSET}"
    )
    source = f"https://github.com/{REPO}/releases/tag/{tag}"
    return f"""---
title: Version {version}
date: {page_date}
---
### **Installer for Windows**
<div style="display: inline-block; text-align: left; margin-top: 0;">
  <a href="{installer}" style="margin: 0;">
    <img src="/windowsdownload.png" alt="Download Pub-Xel Installer" style="width:200px;height:auto;">
  </a>
</div>

### **Download source code**
[Download Pub-Xel source code of current version on GitHub.]({source})

### **Patch Notes**
{notes}
"""


def latest_page(tag: str, version: str, notes: str, page_date: str, previous: list[tuple[str, str]]) -> str:
    installer = (
        f"https://github.com/{REPO}/releases/latest/download/{INSTALLER_ASSET}"
    )
    source = f"https://github.com/{REPO}/releases/latest"
    blocks = [f"#### v{version}\n{notes}"]
    for prev_ver, prev_notes in previous:
        blocks.append(f"#### v{prev_ver}\n{prev_notes}")
    recent = "\n\n".join(blocks)
    return f"""---
title: Version {version} (latest)
date: {page_date}
---
Download the latest version of the App.
### **Installer for Windows**
<div style="display: inline-block; text-align: left; margin-top: 0;">
  <a href="{installer}" style="margin: 0;">
    <img src="/windowsdownload.png" alt="Download Pub-Xel Installer" style="width:200px;height:auto;">
  </a>
</div>

### **Download source code**
[Download Pub-Xel source code of current version on GitHub.]({source})

### **Recent Patch Notes**
{recent}
"""


def previous_versions_from_changelog(changelog: str, current: str, limit: int = 1) -> list[tuple[str, str]]:
    headers = re.findall(r"^## \[(\d+\.\d+\.\d+[^\]]*)\]", changelog, flags=re.M)
    out: list[tuple[str, str]] = []
    for ver in headers:
        if ver == current:
            continue
        try:
            notes, _ = extract_changelog_section(changelog, ver)
        except SystemExit:
            continue
        out.append((ver, site_notes(notes)))
        if len(out) >= limit:
            break
    return out


def assert_installer_asset(meta: dict, tag: str) -> None:
    assets = meta.get("assets") or []
    names = [a.get("name") for a in assets]
    if not assets:
        # Tag may exist before assets finish uploading; warn only.
        print(
            f"Warning: no release assets found for {tag} yet; "
            f"expected {INSTALLER_ASSET}",
            file=sys.stderr,
        )
        return
    if INSTALLER_ASSET not in names:
        raise SystemExit(
            f"Release {tag} is missing stable asset '{INSTALLER_ASSET}'. "
            f"Found: {names or '(none)'}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True, help="Release tag, e.g. v1.0.3")
    parser.add_argument(
        "--changelog-path",
        type=Path,
        help="Optional local CHANGELOG.md (otherwise fetched from GitHub)",
    )
    parser.add_argument(
        "--token",
        default=None,
        help="GitHub token (or set GITHUB_TOKEN / GH_TOKEN env)",
    )
    parser.add_argument(
        "--skip-asset-check",
        action="store_true",
        help="Do not require Pub-Xel_Installer.exe on the GitHub Release",
    )
    args = parser.parse_args()

    import os

    token = args.token or os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    tag, version = normalize_tag(args.tag)
    changelog = fetch_changelog(tag, token, args.changelog_path)
    raw_notes, changelog_date = extract_changelog_section(changelog, version)
    notes = site_notes(raw_notes)
    meta = fetch_release_meta(tag, token)
    if not args.skip_asset_check:
        assert_installer_asset(meta, tag)
    page_date = release_date_iso(meta, changelog_date)

    DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
    version_path = DOWNLOAD_DIR / f"v{version}.md"
    latest_path = DOWNLOAD_DIR / "latest.md"

    version_path.write_text(
        version_page(tag, version, notes, page_date), encoding="utf-8"
    )
    previous = previous_versions_from_changelog(changelog, version, limit=1)
    latest_path.write_text(
        latest_page(tag, version, notes, page_date, previous), encoding="utf-8"
    )

    print(f"Wrote {version_path.relative_to(ROOT)}")
    print(f"Wrote {latest_path.relative_to(ROOT)}")
    print(f"Installer asset contract: {INSTALLER_ASSET}")
    print(f"Version page link: https://github.com/{REPO}/releases/download/{tag}/{INSTALLER_ASSET}")
    print(f"Latest page link:  https://github.com/{REPO}/releases/latest/download/{INSTALLER_ASSET}")


if __name__ == "__main__":
    main()
