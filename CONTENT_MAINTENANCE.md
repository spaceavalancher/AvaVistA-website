# Content maintenance

Content files are UTF-8. Review the build in a browser before opening a change for publication.

| Update | File and fields |
|---|---|
| Tutorial | `content/tutorials.json` is the source of truth. Add a record with a zero-padded string `episode` (for example `"02"`), unique `slug`, editorial `title`, `description`, 11-character `youtube` ID, local `thumbnail`, verified `duration`, and a `documentation` URL. `difficulty`, `version`, `dataset`, `steps` (array) and `output` are optional; omit anything not verified or not applicable. |
| YouTube | Download the published video's official 16:9 thumbnail, e.g. `https://i.ytimg.com/vi/VIDEO_ID/maxresdefault.jpg`, into `assets/` and set `thumbnail` to its `/assets/` path. Confirm the image is real and 16:9 (if max resolution is unavailable, choose an available 16:9 official image). Confirm duration and content on the public video; do not guess a software version or dataset. The privacy-enhanced iframe loads only after activation. |
| User guide | Add a reviewed HTML fragment under `content/` and append its record to `documentation.json` with `slug`, `version`, `tag`, `file`, and public `guide` and `installation` URLs. Add an optional `pdf` URL. Keep each release’s guide at its own route. Use the actual public tag and keep historical references labelled. Update `studio.json`, `studio.html` and `models.json` when a public capability reference changes. |
| Releases | Run the release sync command below. Curate status and package notes in `content/release-review.json`. Direct links require a review entry for the exact package filename and public SHA-256. Add `restriction` to show the release notes instead of a direct link. |
| Example simulation | Add a title, description and public URL to `content/resources.json`. Record provenance and compatibility. Use the original data archive when possible. |
| Gallery | Update `content/gallery.json` and add a reviewed WebP to `assets/`. Provide dimensions, alternative text, model, physical quantity, source and related URL. The first entry supplies the homepage visual. |
| Publication | Add author and year, title, public URL and relationship to the project in `content/publications.json`. Use `citation.json` for official software DOI, Zenodo and BibTeX links when available. |
| Supported model | Update `content/models.json` with the name, original project credit, upstream URL and exact profile limitations. The scope label comes from `studio.json`. |
| Product status | Update `content/products.json` with the name, public status, description and optional page URL. |

## Refresh public releases

```sh
python3 scripts/update_releases.py
```

The standard-library command reads the anonymous public GitHub API, excludes drafts, orders entries by publication time and writes a local manifest. The site uses the newest entry automatically. It captures package filenames, sizes, architectures, SHA-256 digests and attached checksum files. Package filenames outside the recognized platform and architecture pattern remain available from the release link. Use `--check` to compare without writing, or `--from-json PATH` with a saved anonymous API response if terminal networking is unavailable. Review `git diff` and compare against the upstream installation and release notes before publication. Update only content files for release notes and qualifications.

Rerun the build and internal link check. Clear unpublished outputs, local paths and embedded metadata from any proposed image, attachment or recording before adding it. Record the source and intended rights in the publication audit.

## Add Episode 02

1. Verify the published video, its duration, description and any supplementary material with the official channel. Download its official thumbnail as described above.
2. Add a reviewed entry to `content/tutorials.json`, using `"episode": "02"` and a unique slug and video ID. Use `"title": "Episode 02 — …"`; omit unverified and inapplicable optional fields. The build rejects duplicate episode numbers, slugs and video IDs and orders entries numerically.
3. Run `python3 scripts/build_site.py build`, `python3 scripts/check.py` and the browser review in [Validation](VALIDATION.md). Check the new page, navigation, thumbnail and playback before publication. Building the site requires no network.
