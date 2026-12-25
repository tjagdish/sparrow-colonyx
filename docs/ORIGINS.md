# Where to edit the site and check credits

| Change | Source |
| --- | --- |
| Book details, reviews, author, contact, retail links and structured data | `site/index.html`. Also check links and edition details in `site/site.js`, the guide and press kit. |
| Trailer behavior, character stories, book chooser, 360° controls and scene annotations | `site/site.js` |
| Page styles and theater controls | `site/style.css` and `site/theater.css` |
| Reading guide, press sheet and print action | `site/guide.html`, `site/press.html`, `site/sections.js` |
| Press downloads | `site/press/`. Update the ZIP contents together with the two individual photographs and fact sheet. |
| Hero, book covers, film frames and cube faces | `site/media/`. Keep the six matching faces at both resolutions for each location. |
| Private gallery examples | `gift/`. This folder overrides reader files of the same name only when --gift is used. Mirror later edits to shared pages in both copies. |
| Film delivery | `site/stream/`. Each rendition has its own initialization file and numbered segments. The mobile MP4 covers browsers without adaptive playback. |

Save edits to the source files. Build folders are disposable. The original `SHA256SUMS` and `master/trees.json` describe the handoff snapshot. Keep the original commit available for comparison. After editing, use `python3 verify.py --edited` and rebuild both views. For a replacement film, archive the original first and regenerate all streams, the fallback, timing checks and restoration metadata together.

## Film and imagery

The 96-second trailer runs at 24 frames per second. Its delivery frame is 3840 × 2160. The finished film includes material rendered at several resolutions. This package carries the delivered film, its adaptive streams and the social production examples. The [production guide](../production/README.md) covers the three raw environments, the shot projects, the full timeline, audio stems, code and source packs. The unpublished manuscript stays outside the repository.

The film's production notes credit NASA Earth, Moon and star maps, USGS terrain, NYC Open Data building footprints and Poly Haven surface scans. The original score uses orchestral samples. The title lettering and emblem draw on Dan English's cover. The illustrations interpret the book. No author's endorsement of any tool or service is implied.

The four Beyond Earth stills come directly from the active picture of the orbital sequence and retain the 3840 × 1600 composition. Their frame numbers in the finished trailer are 1484, 1591, 1650 and 1884, counting from zero. Restore the master first if you want to extract adjacent frames.

The new view of Earth's night side uses [NASA Earth Observatory’s 2016 Black Marble](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/), grayscale tiles A1 and B1. The projected cloud cover, light levels, sunrise and fictional geometry are artistic interpretations. The city lights do not depict a historical event or predict conditions in 2126.

The original MP4 and UHD stream contain the same encoded picture and sound. `master/container.bin` holds the original file header. `master/packets.json` gives each packet's channel, segment index, byte offset and length. `restore.py` reorders those bytes and checks the complete result. No second large video download or Git LFS account is necessary.

## Public references and notices

- [ColonyX](https://colonyxseries.com/) supplied the published covers, author photograph, biographical details and contact channels.
- [Amazon](https://www.amazon.com/dp/B0HP8L5YHB) and [Apple Books](https://books.apple.com/us/book/sparrow/id6847891972) host the editions and sample options.
- The review excerpts link directly to [BlueInk Review](https://www.blueinkreview.com/book-reviews/sparrow-2/) and [Kirkus Reviews](https://www.kirkusreviews.com/book-reviews/dan-english/sparrow-4/).
- The player includes the light distribution of hls.js 1.7.5. Keep [its license](../site/vendor/hls-license.txt) in the release.
- The self-hosted DM Sans and Newsreader fonts include their [DM Sans notice](../site/fonts/dmsans-OFL.txt) and [Newsreader notice](../site/fonts/newsreader-OFL.txt).

Preserve third-party notices and check the intended publication rights with the author before wider reuse. The package does not grant rights in the novel, artwork, recordings or third-party materials.
