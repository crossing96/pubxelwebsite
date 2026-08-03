# pubxelwebsite — agent guide

Hugo static site for **Pub-Xel** (`https://pubxel.org/`). Marketing, docs, download pages, OncoTwitter info.

## Repo / deploy

| Item | Detail |
|------|--------|
| GitHub | `crossing96/pubxelwebsite` |
| Deploy | Push to `main` → `.github/workflows/gh-pages.yml` → `gh-pages` branch → GitHub Pages |
| App repo | Sibling: `../Pub-Xel` (`crossing96/Pub-Xel`) |

Edit source here (`content/`, `hugo.toml`, theme). Do not hand-edit the published `gh-pages` HTML.

## Version / download pages — agent-run (no GitHub sync)

**Do not** automate download-page updates with GitHub Actions. When the **app version** changes, a Cursor agent should run the generator and commit.

### Sidebar model

Only one page may have `(latest)` in the title:

```
Version X.Y.Z (latest)   ← newest
Version A.B.C
Version ...
```

There is **no** separate `latest.md`. The newest version page owns Hugo alias `/download/latest/` so the nav “Download” link keeps working.

### When

- New Pub-Xel release / new `CHANGELOG.md` section `## [X.Y.Z]`
- User asks to update download pages for a version

### How (generator does this)

1. Ensure `../Pub-Xel/CHANGELOG.md` has `## [X.Y.Z]` notes.
2. Prefer the GitHub Release already having stable asset **`Pub-Xel_Installer.exe`**.
3. Run:

```powershell
# From this repo root:
python .\scripts\generate_download_page.py --tag vX.Y.Z --changelog-path ..\Pub-Xel\CHANGELOG.md
```

4. The script will:
   - **Add** `content/download/vX.Y.Z.md` titled `Version X.Y.Z (latest)` (with `/download/latest/` alias)
   - **Demote** the previous latest page: remove `(latest)` from its title and drop that alias
   - **Delete** legacy `content/download/latest.md` if present
5. Review, commit, and push to `main` so Pages goes live.

### Contracts

| Contract | Value |
|----------|--------|
| Installer filename on every Release | `Pub-Xel_Installer.exe` |
| Version page link | `.../releases/download/vX.Y.Z/Pub-Xel_Installer.exe` |
| Notes | From Keep a Changelog headings in `Pub-Xel/CHANGELOG.md` |
| Dates | Use real release dates (not fake future dates) so Hugo sorts newest first |
| Footer | Every download page ends with `[View update log](https://github.com/crossing96/Pub-Xel/wiki/Update-Log)` |

## Local preview

```powershell
hugo server
# optional Tailwind rebuild (if editing theme CSS):
npm run develop
```

CI runs `hugo --minify` only (not `npm run build:css`).

## Layout

| Path | Role |
|------|------|
| `content/` | Markdown pages |
| `content/download/` | Per-version pages only (`vX.Y.Z.md`); newest has `(latest)` + `/download/latest/` alias |
| `scripts/generate_download_page.py` | Agent/tool to generate download Markdown from CHANGELOG |
| `hugo.toml` | Site config, menus, `baseURL` |
| `themes/digitalgarden2/` | Theme (vendored) |
| `static/` | Static assets |
| `.github/workflows/gh-pages.yml` | Build + deploy on push to `main` |
