# Technical and scientific audit

## Public release reconciliation

The live anonymous GitHub API returned one published release on 11 December 2026. **AvaVistA Studio v0.4.0-beta.1-dev.6c.4** is a binary prerelease published that day at 11:44 UTC. GitHub lists four packages for Apple Silicon macOS, Intel macOS, Windows x64 and Linux x64, each with a published digest and a separate checksum file. The website imports the exact asset names and uses the API's byte counts for MiB display. The public installation guide describes ad hoc macOS signing, the unsigned Windows preview executable and Linux AppImage guidance.

Technology Preview II (`v0.4.0-beta.1-dev.5f.2`) and Technology Preview I (`v0.3.0-alpha.9c`) appear in older cached listings. Neither appeared in the live API inventory, so the website removed their download entries. Technology Preview II remains the named baseline of the publicly documented HTML, Studio and model reference. The latest binary announcement provides package details without an itemized feature changelog.

## Capabilities and provenance

- The documented baseline describes GPU 3D exploration, timelines, native probes, virtual instruments, solver-dependent diagnostics and report composition. Avalanches and landslides are explored from saved simulation outputs.
- SHALTOP, MATTER, r.avaflow, AvaFrame and Landslide-HySEA are described with profile-specific limits. Model projects and publication references are credited independently.
- Studio is the distributed desktop application. Compute and Immersive are future ecosystem components. Only capabilities supported by public documentation are described.
- The HTML guide was written for the site and scoped to Technology Preview II. No cleared current PDF or Studio-ready example archive was verified. Public tutorial videos are linked in the tutorial catalogue, alongside publicly accessible projects and case resources.
- Original AvaVistA software components are identified as MIT licensed by the public distribution repository. Package dependencies and upstream model resources carry their own terms.

## Sources

- [Public release API](https://api.github.com/repos/adakite/AvaVistA-preview/releases)
- [Current binary preview](https://github.com/adakite/AvaVistA-preview/releases/tag/v0.4.0-beta.1-dev.6c.4)
- [Public repository and documented baseline](https://github.com/adakite/AvaVistA-preview)
- [Public installation guide](https://github.com/adakite/AvaVistA-preview/blob/main/INSTALLATION.md)
- [PHYGRAV simulations and Blatten example](https://phygrav.ipgp.fr/Simuls/Shaltop/)
