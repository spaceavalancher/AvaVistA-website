# Pre-publication validation

| Check | Result |
|---|---|
| Preserved baseline | `6aed8a2` remains the initial website commit. The revised tree is committed separately. |
| Public releases | Read the live anonymous GitHub API using Chrome and saved its JSON locally. The manifest generator consumed that response and reproduced its output in check mode. GitHub returned one published prerelease, `v0.4.0-beta.1-dev.6c.4`, with four packages and four checksum attachments. No package executables were run. Payload digests were read from the API and were not calculated from downloaded binaries. |
| Static validation | Twelve pages passed checks for required routes, local links, fragments, asset presence, unique IDs, one primary heading per page, alternative text, canonical URLs and sitemap coverage. Python and JavaScript syntax checks passed. |
| Chrome visual review | Opened a local copy with file-relative links in Chrome. Inspected the homepage at desktop size and with 768 px and 390 px device emulation, and checked responsive navigation, image clarity, the Downloads view and versioned guide. DevTools showed zero page console messages during those checks. |
| Screenshots | Captured the homepage at 1440, 768 and 390 CSS pixels and the desktop gallery in `review/chrome-manual/`. The homepage captures predate the final release metadata refresh. They show the reviewed layout and media. |
| Playwright | Added a reproducible macOS Chromium and WebKit workflow. The agent environment could not install Playwright from its package index. The automated cross-engine run remains pending. |
| Content | Reviewed the final website inventory. The three historical WebP crops were visually checked, searched for visible paths with OCR, and stripped of metadata. The versioned guide includes original website text and public references. See [Publication audit](PUBLICATION_AUDIT.md). |
| Deployment | DNS and workflows are prepared for both accounts. GitHub account-level domain verification and actual Pages, DNS and TLS behavior remain pending. |

## Run the macOS browser review

Use Python 3.12 and run these commands from the website checkout.

```sh
python3.12 -m venv .venv-review
.venv-review/bin/python -m pip install -r requirements-review.txt
.venv-review/bin/python -m playwright install chromium webkit
.venv-review/bin/python scripts/browser_review.py
```

The test serves the static build into Playwright at the final custom origin using request interception. It needs no local HTTP server or DNS. It checks every generated route at 1440 × 1000, 768 × 1024 and 390 × 844, then tests keyboard focus, navigation, checksum disclosure, image decode and resolution, console and request failures, and the 404. Full-page captures are saved under `review/<engine>/<viewport>/`. Run with `--browser chromium` or `--browser webkit` to select one engine.

The macOS **Browser review** GitHub Actions workflow runs the same tests and captures each engine’s screenshots as a workflow artifact. This validates the build and layout independently of the public deployment.
