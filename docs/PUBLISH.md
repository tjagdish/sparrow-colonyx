# Moving Sparrow to the author's website

## Temporary GitHub Pages handoff

[The handoff website](https://tjagdish.github.io/sparrow-colonyx/) includes the gallery and [strategy](https://tjagdish.github.io/sparrow-colonyx/social.html#strategy). Its HTML requests search exclusion. The site, source, repository history and [release downloads](https://github.com/tjagdish/sparrow-colonyx/releases/tag/sparrow-v13-production) are public during the handoff. Anyone may save a copy.

To update the preview after an approved change, push the tested edits to `main`, open [Publish Sparrow](https://github.com/tjagdish/sparrow-colonyx/actions/workflows/pages.yml), select **Run workflow**, choose **main**, then choose **handoff** for the full preview or **reader** to omit the gallery. A normal push does not publish the website. Both options retain search exclusion. The workflow deploys only the selected build. Reopen the deployed URL and check playback and page links after it succeeds.

### Finish the handoff

1. Save a clone including the tags and the five production ZIPs. A standard clone does not include release downloads. Run `python3 verify.py` in a clean checkout and `python3 assets.py --check` under `production/` after installing the packs.
2. Give the author access to the destination repository. Check that the author can edit, run the build and restore the film before removing the temporary link. If ownership changes, update repository references in the documentation and `production/assets.py`. Check the new Pages URL and send it to the author through an approved channel.
3. When the owner is ready, unpublish the site under **Settings → Pages**. Disable the publishing workflow to prevent a new deployment. Make the repository private under **Settings → General → Danger Zone** if it is staying with its current owner. Verify both URLs in a signed-out session. Making the repository private preserves the original work. It cannot recall downloaded files or public forks.

## Prepare the permanent reader site

For a long-term reader launch, keep the source files separate from the public reader site. Configure any build integration with `dist` as the only publish directory. Disable automatic deployments until the author approves a release. Never serve the project root.

## Prepare a preview

1. Use a current checkout or the source archive from the owner. Never place access tokens in a prompt or source file.
2. Run `python3 verify.py` once before editing. It compares original files, checks the site and recovers the full trailer in memory. Use `python3 verify.py --edited` to run functional checks after intentional edits.
3. Run `python3 build.py`. This writes a fresh reader edition to `dist/` without the gallery. The local build performs no network operations.
4. Run `python3 preview.py` for a local review. To test a subdirectory, run `python3 preview.py --mount /books/sparrow/` and open http://127.0.0.1:8000/books/sparrow/. The player needs HTTP for adaptive streaming.
5. Check the host's storage, transfer pricing, allowed file sizes and domain support. Ask before accepting charges or making anything accessible to others. Use access controls for a confidential staging link. Search exclusion alone leaves a URL open to anyone who knows it.

## Configure the host

A static HTTPS host is sufficient. Every reader asset uses a relative path. Preserve filenames, letter case and directory structure. Upload the full contents of a single build together. Disable single-page redirects that return HTML for missing files. Avoid rewriting media or injecting scripts. Keep the font and player notices beside their files.

| File type | HTTP Content-Type |
| --- | --- |
| `.m3u8` | `application/vnd.apple.mpegurl` |
| `.m4s` | `video/iso.segment` |
| `.mp4` | `video/mp4` |
| `.woff2` | `font/woff2` |
| `.webp` | `image/webp` |
| `.zip` | `application/zip` |

Use HTTP byte ranges for MP4 and media segments. Set scripts and styles to valid JavaScript and CSS types. Map the root to `index.html`. Check the host's treatment of the `_headers` file and apply equivalent policies in the host's settings where necessary. On a staging host, keep the robots meta tags and add an HTTP `X-Robots-Tag: noindex, nofollow, noarchive` header to all paths.

The media and script filenames stay stable across editions. Use revalidation or clear cached files at each release. Avoid serving a playlist from one version against segments from another.

## Review with the author

- Check the spelling of names, approved cover artwork, photo credits, publication dates, edition identifiers, review excerpts and contact channels. Confirm the paperback ISBN against the current retail edition. Verify permissions for the trailer, music, images and promotional use.
- Open the site on a phone and a desktop. Confirm the paused opening, Space or tap to play, seek, sound, quality changes, full screen and closing after rotation. Check picture and sound at the ending.
- Open the two 360° locations, all six character accounts, the samples, retail pages and reviews. Download the press ZIP and print the guide. Check the footer and keyboard navigation.
- In the reader build, check that `social.html`, `gift/`, `social-kit/`, `master/`, all social files and dotfiles are absent. Requests for missing files should return 404 or 403. Do not publish an old gallery from a previously reused directory.

## Switch the domain only with approval

Take a restorable copy of the previous site. Record the old host, domain mappings, redirects, TLS settings and current DNS values. Save a copy of the release being deployed and its commit ID. Identify who controls the domain. Prepare old-to-new redirects with the author. Preserve mail delivery, domain verification and unrelated subdomains.

If the author wants search results, build again with the approved public HTTPS address. The following address is a placeholder.

```sh
python3 build.py --public-url https://books.example.org/
```

This changes local files only. It removes the preview indexing restrictions, sets canonical links and absolute sharing metadata and creates a sitemap. At a root domain it also creates `robots.txt`. At a subpath, add the sitemap to the existing root robots file only with the owner's permission. Check for separate indexing restrictions at the host. For a link-only edition use the default build instead. `--public-url` cannot be combined with `--gift`.

After the author approves the exact destination and release, upload the contents of `dist/` to a clean destination. Follow the chosen host's domain verification flow. Change only the approved domain records if necessary. Confirm the certificate, redirects, search settings and page links from outside the network. Repeat the playback and download checks against the final domain.

## Restore the previous version if needed

Retain the previous host during the transition. If the new site fails a critical check, restore the previous deployment or switch the approved web records back to their saved values. Recheck TLS, home, media and contact links. Save what failed and retest the fix on staging before another switch.
