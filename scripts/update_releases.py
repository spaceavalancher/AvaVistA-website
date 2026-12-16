#!/usr/bin/env python3
"""Refresh the static manifest from GitHub's anonymous public releases API."""
import argparse
import json
import re
from urllib.request import Request, urlopen

from build_site import ROOT, asset_link, read

API = "https://api.github.com/repos/adakite/AvaVistA-preview/releases"
PATH = ROOT / "content" / "releases.json"
PACKAGE = re.compile(r"(macos|windows|linux)-(arm64|intel|x64|x86_64)(?:-gpu)?\.(dmg|exe|appimage|zip|tar\.gz)$", re.I)


def public_releases():
    page = 1
    while True:
        request = Request(f"{API}?per_page=100&page={page}", headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "AvaVistA-website-release-sync",
        })
        with urlopen(request, timeout=20) as response:
            batch = json.load(response)
            has_next = 'rel="next"' in response.headers.get("Link", "")
        yield from batch
        if not has_next:
            break
        page += 1


def package(tag, raw, reviews):
    filename = raw["name"]
    match = PACKAGE.search(filename)
    if not match or raw["state"] != "uploaded":
        return None
    platform, cpu, _ = match.group(1).lower(), match.group(2).lower(), match.group(3)
    arches = {"arm64": "ARM64", "intel": "x86_64", "x64": "x86_64", "x86_64": "x86_64"}
    labels = {"macos": "macOS · Apple Silicon" if cpu == "arm64" else "macOS · Intel",
              "linux": "Linux", "windows": "Windows"}
    digest = (raw.get("digest") or "").removeprefix("sha256:")
    digest = digest if re.fullmatch(r"[a-f0-9]{64}", digest) else ""
    if raw["browser_download_url"] != asset_link({"version": tag}, filename):
        raise ValueError(f"Unexpected download URL for {filename}")
    asset = {"platform": labels[platform], "arch": arches[cpu],
             "size": f'{raw["size"] / 2**20:.2f} MiB', "file": filename, "sha256": digest}
    review = reviews.get(filename, {})
    if digest and review.get("sha256") == digest:
        asset.update({key: review[key] for key in ("restriction", "note") if key in review})
    else:
        asset["restriction"] = "Read the upstream notes for installation and package qualification."
    return asset


def manifest(releases, reviews):
    rows = []
    published = (row for row in releases if not row["draft"] and row["published_at"])
    for row in sorted(published, key=lambda value: value["published_at"], reverse=True):
        tag = row["tag_name"]
        review = reviews.get(tag, {})
        status = "Public release"
        if row["prerelease"]:
            status = "Prerelease"
            label = re.search(r"\b(alpha|beta|rc)\b", tag.lower())
            if label:
                status = f"{label.group(0).capitalize()} prerelease"
        record = {"version": tag, "title": review.get("title", row.get("name") or tag),
                  "status": review.get("status", status), "date": row["published_at"][:10],
                  "note": review.get("note", "See the upstream release notes for changes and platform requirements.")}
        assets = [a for raw in row["assets"] if (a := package(tag, raw, review.get("assets", {})))]
        if any(a["name"] == "SHA256SUMS.txt" and a["state"] == "uploaded" for a in row["assets"]):
            record["checksums"] = "SHA256SUMS.txt"
        uploaded = {raw["name"] for raw in row["assets"] if raw["state"] == "uploaded"}
        for asset in assets:
            sidecar = asset["file"] + ".sha256"
            if sidecar in uploaded:
                asset["checksum_file"] = sidecar
        if assets:
            record["assets"] = sorted(assets, key=lambda a: (
                {"macos": 0, "windows": 1, "linux": 2}.get(a["platform"].split(" ")[0].lower(), 3),
                a["platform"], a["file"]))
        rows.append(record)
    if not rows:
        raise ValueError("No public releases returned. The existing manifest was kept.")
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare without writing")
    parser.add_argument("--from-json", help="use a saved anonymous API response")
    args = parser.parse_args()
    from pathlib import Path

    source = json.loads(Path(args.from_json).read_text()) if args.from_json else public_releases()
    try:
        updated = manifest(source, read("release-review"))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f"Could not refresh releases: {error}\n")
    if args.check:
        if updated != read("releases"):
            parser.exit(1, "Public release manifest differs from the checked-in snapshot.\n")
    else:
        temporary = PATH.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(updated, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temporary.replace(PATH)
    print(f'{len(updated)} public releases. Newest: {updated[0]["version"]}')
