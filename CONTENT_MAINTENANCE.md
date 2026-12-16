# Content maintenance

Content files are UTF-8. Review the build in a browser before opening a change for publication.

| Update | File and fields |
|---|---|
| Tutorial | `content/tutorials.json`. Add a record with `slug`, `title`, `description`, `difficulty`, `duration`, `version`, `steps` (array), `output`, and `documentation` (URL). Add `dataset` and `youtube` when cleared. |
| YouTube | Add the actual 11-character video ID under `youtube`. The iframe only loads after the visitor selects Load YouTube video. |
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
