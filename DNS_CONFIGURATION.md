# GitHub Pages and DNS

The site uses the GitHub Actions publishing source. In this mode GitHub ignores a repository or artifact CNAME file. Set the custom domain in the repository’s **Settings → Pages** instead. The DNS CNAME is a separate record.

## Choose and verify the owner

| GitHub repository | Use when | Namecheap CNAME target |
|---|---|---|
| `spaceavalancher/AvaVistA-website` | Preferred if personal **Settings → Pages** under `spaceavalancher` lists `geophysx.edu.eu.org` as verified | `spaceavalancher.github.io` |
| `adakite/AvaVistA-website` | If the parent is unverified and GitHub allows `adakite` to verify `avavista.geophysx.edu.eu.org` in its Pages settings | `adakite.github.io` |

GitHub reserves immediate subdomains to the verified owner. Follow any GitHub-generated TXT challenge for the exact hostname and retain that TXT record. Leave the geophysX parent domain and its existing site configuration alone. Check account identity and repository availability while authenticated. An anonymous 404 is inconclusive.

```sh
# Select exactly one after checking account Pages settings.
owner=spaceavalancher
# owner=adakite
gh auth status
gh api user --jq .login
gh repo view "$owner/AvaVistA-website" --json nameWithOwner,visibility
```

## Publish after approval

Run the build and browser review in the local website checkout. Export the approved tree into an empty repository so the initial local baseline and its superseded image blobs stay local.

```sh
python3 scripts/update_releases.py --check
python3 scripts/build_site.py build
python3 scripts/check.py
git status --short
publish_dir="$(mktemp -d)"
git archive HEAD | tar -xf - -C "$publish_dir"
cd "$publish_dir"
git init -b main
git add .
git diff --cached --check
git diff --cached --stat
git commit -m "Publish AvaVistA website"
git log --oneline --all
gh repo create "$owner/AvaVistA-website" --public --source=. --remote=origin --push
```

Set **Settings → Pages → Build and deployment → Source** to **GitHub Actions**. Run the workflow, then set **Custom domain** to `avavista.geophysx.edu.eu.org` and save it before adding the Namecheap CNAME. If GitHub cannot yet accept the setting, check the domain ownership and workflow result before changing DNS.

```sh
gh workflow run pages.yml --repo "$owner/AvaVistA-website" --ref main
gh run list --workflow pages.yml --repo "$owner/AvaVistA-website" --limit 5
```

Under **Namecheap → Domain List → Manage → Advanced DNS → Host Records**, add this one record.

| Field | Value |
|---|---|
| Type | CNAME Record |
| Host | `avavista` |
| Value | `spaceavalancher.github.io` if verified under spaceavalancher, otherwise `adakite.github.io` |
| TTL | Automatic |

Use the host only, without protocol or repository path. Preserve the apex, www and dralucas records and existing verification records. Use a DNS CNAME and avoid URL redirects and wildcards. When the Pages DNS check passes and the certificate is ready, enable **Enforce HTTPS**.

```sh
dig +short CNAME avavista.geophysx.edu.eu.org
curl -I --max-time 10 http://avavista.geophysx.edu.eu.org
curl -I --max-time 10 https://avavista.geophysx.edu.eu.org
curl -I --max-time 10 https://avavista.geophysx.edu.eu.org/documentation/
```

Expect the chosen GitHub host, an HTTPS redirect, and successful HTTPS responses. Check canonical URLs, navigation, downloads and the custom 404 from the custom hostname. Internal links are root-relative and are intended for the root of the custom domain.

- [Verify a Pages custom domain](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/verifying-your-custom-domain-for-github-pages)
- [Manage a Pages custom domain and HTTPS](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site)
- [Deploy Pages with GitHub Actions](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages)
