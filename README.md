# AvaVistA website

Independent static website for AvaVistA. Public software releases are maintained in [AvaVistA-preview](https://github.com/adakite/AvaVistA-preview/releases).

## Preview and build

From this repository, run the preview with Python 3.9 or later.

```sh
python3 scripts/build_site.py preview
```

Open http://127.0.0.1:8000/. Use Ctrl+C to stop the server. Use `--port 8080` if needed.

```sh
python3 scripts/build_site.py build
python3 scripts/check.py
```

The build produces `_site/`. Only that directory is uploaded to Pages. The build has no third-party dependencies and makes no network requests.

## Refresh the release manifest

```sh
python3 scripts/update_releases.py
```

The build reads the checked-in manifest offline. See [browser review](VALIDATION.md#run-the-macos-browser-review) for Chromium and WebKit instructions on macOS.

## Maintaining the site

See [Content maintenance](CONTENT_MAINTENANCE.md), [Technical and scientific audit](TECHNICAL_AUDIT.md), [Publication audit](PUBLICATION_AUDIT.md), and [Validation](VALIDATION.md).

## Deploying

Follow [DNS and deployment setup](DNS_CONFIGURATION.md) after publication is approved and GitHub ownership is verified. Pushing main checks the build. Publishing requires manually running the Website workflow on main.
