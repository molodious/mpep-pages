# MPEP Psychrometric Chart & Calculator

Single-file browser tool for PE Mechanical exam prep. Calculates moist-air state
properties and plots state points, process connectors, and a full psychrometric chart
at the entered pressure.

Current version: **1.0.1**. Published at
`https://mechanicalpeexamprep.com/psychrometrics/` (WordPress page 3901).

## Source layout

- `../psychrometrics.html` - the deployable tool at the repo root. CSS, JavaScript, SVG
  chart, and the MPEP logo are embedded. No build step, no backend, no accounts.
- `SPEC.md` - requirements, equations, layout, and design decisions.
- `VALIDATION.md` - reference values, self-test instructions, and manual QA checklist.
- `CHANGELOG.md` - release history.

## Run locally

Open `psychrometrics.html` from the repo root in a current Chrome, Edge, Firefox, or
Safari.

For the numeric self-test, open `psychrometrics.html?selftest=1` and check the console,
or run `window.MPEPSelfTest()`.

## Change control

This repository is the source of truth and the deploy mechanism.

- `pages.json` maps `psychrometrics.html` to WordPress page 3901 and `/psychrometrics/`.
- `deploy_ci.py` wraps the page in a `wp:html` block, sets the Elementor Canvas
  template, updates the page through the WordPress REST API, and clears the Elementor
  cache. For this page it also base64-encodes the inline script, because WordPress
  `convert_chars` rewrites `&&` to `&#038;&#038;` and breaks the JavaScript.
- GitHub Actions deploys only changed HTML files when `main` is pushed.

Recommended process:

1. Work on a branch, not directly on `main`.
2. Run `psychrometrics.html?selftest=1`; it must report 0 failures.
3. Open a PR and review the diff.
4. Merge to `main`. Actions deploys in about a minute.
5. Purge the Cloudflare cache for `/psychrometrics/` after publish. This is automatic
   when `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ZONE_ID` are set; otherwise purge the URL
   manually. The deploy script clears Elementor cache, not Cloudflare.
6. Tag releases such as `psychrometrics-vX.Y.Z` and update `CHANGELOG.md`.

## Bug reports

Use the **Psychrometrics bug** GitHub issue template. Include the version shown in the
chart metadata, browser/OS, exact steps, expected vs actual, console errors, and a
screenshot. Ask the reporter to try `?selftest=1` first.

## Release checklist

1. Edit `psychrometrics.html` on a branch.
2. Bump `TOOL_VERSION` and the static `versionMeta` text, and add a `CHANGELOG.md` entry.
3. Run the local checks:
   ```bash
   npm install
   npx playwright install chromium
   npm run validate
   ```
   Or open `psychrometrics.html?selftest=1` and confirm 0 failures.
4. Open a PR. The **Validate psychrometrics** workflow runs the numeric self-test plus a
   blank-start UI check and must pass.
5. Merge. `Deploy to WordPress` updates page 3901.
6. Purge Cloudflare for `/psychrometrics/` and verify the live URL, version string, and
   a quick add-point/connector flow.

The page is published. Future updates still deploy through this repo; the deploy updates
its content but does not change its status.

### Rollback

```bash
git log --oneline -- psychrometrics.html
git checkout <good-sha> -- psychrometrics.html
git commit -m "Revert psychrometrics to <good-sha>"
git push
```

Actions redeploys the restored file. The version string in the chart metadata identifies
what is live.

## WordPress notes

- Page ID: 3901.
- URL: `https://mechanicalpeexamprep.com/psychrometrics/`.
- Elementor Canvas is set by the deploy script; the tool supplies its own MPEP header.
- The page status is draft until manually published.
- No theme header/footer is wrapped around the tool in Canvas mode.

If the site ever needs the theme header/footer around the tool, host the file at a
static path and use an iframe instead. The current pipeline updates page content.

## CTA

The header "Explore MPEP courses" button points to
`https://mechanicalpeexamprep.com/courses/`.

## Print and PNG

- Print uses Letter landscape, one page. The chart shrinks automatically when there are
  more than 4 points or 3 connectors.
- PNG exports the chart plus the point table at 2000 px width.
- Both hide the editor, range toggles, cursor, and advanced rows.

## Known limitations

- The chart is dense with both low and high range toggles on.
- Pressure is limited to 2-20 psia so the 110 F chart remains below the boiling point.
- Free-text annotations are deferred.
- Process presets (coil ADP, bypass factor, mixing mass balance) are post-v1.

## Remaining

- Add links from course pages when requested.
- Purge Cloudflare for `/psychrometrics/` after any future update (edge HTML TTL 2 h).
