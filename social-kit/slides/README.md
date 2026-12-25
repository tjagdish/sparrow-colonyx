# Two picture stories for Sparrow

Use these as two separate posts. Each ZIP contains five 1080 × 1350 JPEGs in reading order. Unzip the album, select 01 through 05 and keep the portrait crop. Copy the matching caption from [posts.json](posts.json). Each image has its own description that includes the words on the card.

### Under the desert

Start with [New Mexico](../../gift/Sparrow-Underground-01.jpg) and [download the tour](../../gift/Sparrow-Underground.zip). The opening asks where two thousand people can hide. The answer takes the reader from shifting grow racks to a reactor with no cold restart. Space appears only after we see what it costs to stay alive underground.

Show this post to readers who enjoy the engineering of survival. If you can put a link on the post or in the profile, choose one tested retailer page with a sample. On Facebook, add the link after the caption. On Instagram, point to that same destination from the profile. Only mention a profile link once it is in place.

Look for visits to the sample or retailer. If you can only count clicks, label them as clicks. If readers ask how the plants share sunlight, make the next tour about what grows in a single dome.

### One small thing

Start with [Earth at dawn](../../gift/Sparrow-Keepsake-01.jpg) and [download the book club game](../../gift/Sparrow-Keepsake.zip). A seed, a shell and a key are suggestions for readers. These are imagined answers to a discussion question. They reveal nothing about what the characters pack.

For a group planning its next book, try the game before choosing a title. Give everyone one minute to write down an object. Guess each other’s answers. Keep the list and come back to it at the end of the book. If a reader asks for the full discussion guide, send the public reader edition’s guide once the author approves its release.

Count specific requests for the guide or a group read alongside shares. A comment about a keepsake can lead to an excellent conversation even when no one buys. Ask the reader whose story the object holds. Get permission before featuring a response elsewhere.

## Why the two posts differ

- [BookBub’s carousel examples for authors](https://insights.bookbub.com/easy-ideas-authors-grow-instagram-audience/) informed the large opening questions, contrast and repeated navigation. The cover closes both sequences.
- [Buffer’s carousel guidance](https://buffer.com/resources/instagram-marketing/) favors a story that advances with each image. Each stop in the tour adds a new constraint. Each example in the game suggests a different kind of attachment.
- [Later on shareable slides](https://later.com/blog/instagram-algorithm-strategy/) helped shape a second post a club host can use without a sales pitch or a plot summary.
- [BookBub’s guide to Bookstagram](https://insights.bookbub.com/bookstagram-for-authors/) describes a reader community. Judge the two posts by their different jobs. These examples have no measured sales results yet.

## Edit or regenerate

The package needs Node 20 or newer, npm, FFmpeg, zip and unzip. Run these commands from the repository root. The proof command writes a contact sheet and individual test cards to work/. The final command reads the source frames again, creates the two archives and writes refreshed caption data beside the export folder.

```sh
cd social-kit/slides
npm ci --ignore-scripts --no-audit --no-fund
npm run proof
npm run render
```

Change the questions, captions, crops and image descriptions in [design.mjs](design.mjs). The two layouts and checks are in [compose.mjs](compose.mjs). The output is in export/. To compare an alternative design, set SLIDE_OUT to a fresh directory such as work/alternate/export. The six stills in `media/` preserve the original albums. The renderer reads new frame numbers from the packaged movie. To replace all six stills with frames from the latest trailer, run `SPARROW_SITE=../../site SLIDE_OUT=work/alternate/export npm run render` from this folder. Check the imagery and descriptions together. Frame 1710 now shows Janet’s name.

The tour uses wide.webp, the growing dome’s pz view and frames 722, 773 and 1591 of the original social edit. The game uses dawn.jpg, frames 1710, 1673 and 1511, and stars.webp. Both layouts use the included fonts and original book cover. The tour facts correspond to chapters 1, 25, 60, 63 and 65. The discussion game builds on the opening exercise in [the book club guide](../../site/guide.html). All card text is original promotional copy.

Review the exported cards on a phone before updating the gallery. Keep production recipes and social examples separate from the reader site. The commands do not publish, upload or schedule posts.
