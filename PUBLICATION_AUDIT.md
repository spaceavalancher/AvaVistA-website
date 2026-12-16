# Publication audit

The final website tree contains original English copy, public release and scientific metadata, and five curated images. The Pages artifact includes generated HTML, CSS, JavaScript, the sitemap, robots file and the images below.

| Material | Provenance and review |
|---|---|
| `assets/icon.png` | Exact official PNG from the public AvaVistA-preview commit `55cad1b89bc88ddcfdca0000a83bbf909d21860c`. |
| `assets/favicon.png` | 48-pixel, metadata-stripped derivative of the official PNG. |
| `assets/flow.webp` | 1600 × 1060 viewport crop of `assets/media/poster.png` from the same public commit. |
| `assets/flow-sequence-2.webp` and `assets/flow-sequence-22.webp` | 1600 × 1060 viewport crops of two historical demonstration frames under `assets/screenshots/` in the same commit. The filename markers refer to recording order. |
| `content/guide.html` | Original HTML reference for the documented Technology Preview II workflows. Reviewed against the public project documentation. Contains workflow and interpretation guidance, generic verification commands and public links. |
| Release and model content | The release snapshot comes from the live anonymous release API. The Studio and model reference uses the public documentation and is labelled with its documented version. |
| `assets/tutorial-Ii5J_jdqnYg.jpg` and `assets/tutorial-UKweSyai91Q.jpg` | Official published AvaVistA Studio YouTube thumbnails, retrieved from `i.ytimg.com/vi/VIDEO_ID/maxresdefault.jpg`; displayed locally for the linked videos. |

The historical visualization crops omit the sidebar, probe readout and window title. Their WebP metadata was stripped. The selected field in the source is raw SHALTOP thickness with material shading. The colour presentation is illustrative and has no retained quantitative legend. No simulation source data, binary packages, local manuals, institutional marks or private development files are in the revised tree.

Commit `6aed8a2` remains the initial local baseline. It includes superseded MATTER and HySEA images from local distribution staging whose exact public bytes were unverified. Export the reviewed tree into a fresh Git repository as described in [DNS_CONFIGURATION.md](DNS_CONFIGURATION.md) so those historical blobs stay local. Browser captures also stay local in the ignored `review/` directory.
