# Previous family and convoy cuts

This folder preserves the earlier experiments. The four current exports, story copy, sound mix and rebuild instructions are in [the portrait editor](../reels/README.md). The original notes below pertain to the superseded edits.

## Two ways into Sparrow

Start with one short on the channel where readers already answer Dan. Give them a way to read a sample on the same device. Test the other short with the same link placement and a similar posting window. The clips run for 16 seconds each. Both end on the actual book cover.

| Film | File | Poster | Reader question |
| --- | --- | --- | --- |
| Four names | [MP4](export/four-names.mp4) | [JPG](export/four-names.jpg) | What would a parent do? |
| Inside job | [MP4](export/inside-job.mp4) | [JPG](export/inside-job.jpg) | What would a mission leader risk? |

## Four names

The emotional turn comes when the camera reveals the fourth name. Eric included his mother. Use this one for readers drawn to families under pressure or a book club looking for a question to discuss.

**Post copy**

> Twelve-year-old Eric scratches four names into a stone in the New Mexico desert. His mother is hundreds of miles away, caring for her brother. If she misses the flight, should his father take Eric and his sister off Earth without her?
>
> Read a free sample of Sparrow by Dan English on Apple Books.
>
> #ScienceFiction #BookClub

**Cover description**

Four family names carved into a stone beneath the Milky Way. The words read “Four names. Three people.”

**On-screen story**

Eric carves four names. Only three of them are here. His mother is hundreds of miles away. If she misses the flight off Earth, does Dad take the kids without her?

**Follow-up**

If readers say David should wait, ask how they would explain the risk to the children. If readers say he should go, ask what they would leave for Janet. Let the answers lead the next post. Keep the ending private.

## Inside job

Lead with the breach of trust. Reveal the cargo after the reader understands the danger. This is the first clip to try with readers who prefer a survival thriller.

**Post copy**

> Someone knew where to ambush a supply convoy. In two days, Sparrow expects another delivery. This one carries water for 2,000 people. Would you send it?
>
> Read a free sample of Sparrow by Dan English on Apple Books.
>
> #SciFiBooks #ThrillerBooks

**Cover description**

Yellow buses race toward a wall of dust beneath the words “The route was secret.”

**On-screen story**

The route was secret. So was the timing. Who tipped off the attackers? The next convoy is due in two days. It carries water. Would you risk sending it?

**Follow-up**

Give readers the second decision from the council. The shipment has no escort planned. Who gets to know the route if the governor sends a security team? Avoid naming a suspect.

The scripts are original promotional copy. The first draws on chapters 3, 26 and 90. The second draws on the council’s discussion in chapter 7. Trailer montage combines different moments. The buses and depot illustrate the larger danger. The ambush discussed by the council involved supply trucks.

## From the video to the first page

- Put the [Apple Books edition](https://books.apple.com/us/book/sparrow/id6847891972) where readers can tap it. On iPhone, use the sample on the book page. Check the destination in your market before publishing. [Apple’s iPhone guide](https://support.apple.com/guide/iphone/buy-books-and-audiobooks-iphab21972d/ios) explains the book detail page.
- On a computer, the [Amazon paperback](https://www.amazon.com/dp/B0HP8L5YHB#pbooksReadSample) has another sample path. [KDP explains the mobile restriction for print](https://kdp.amazon.com/en_US/help/topic/G200644250). If the sample is unavailable on the target phone, change the link and the final line of the caption before publishing.
- For a platform with working profile links, point readers to the correct sample in the profile. In a linked Facebook post, put the URL directly after the sample invitation. Never include a private gift or repository link.
- After seven days, record reach, completed plays, profile visits and any sample-link clicks available from the platform or an approved link service. Compare clicks per 1,000 people reached on the same platform. A click can show interest. Only purchase data can confirm a sale.
- If the discussion is lively but clicks are scarce, check the sample route on your phone. Then try a reply video addressing the most common objection. If the opening loses viewers, retest only that line. The two films differ in several ways, so a result favors a whole approach. Repeat the test before committing to a series.

## Evidence and limits

[TikTok’s creative guidance](https://ads.tiktok.com/resources/help/article/creative-best-practices?lang=en) informed the early question, portrait crop, text and clear final action. Its advice is for advertising. Organic performance depends on the audience.

A [2025 study of 663 people who follow BookTok creators](https://doi.org/10.1007/s13278-025-01542-8) connects attitudes toward recommendations with intentions to read. The survey skewed young and female. It measured intentions and cannot predict sales of this novel. A useful next test is to let a reader who has actually read the book explain one choice in their own words. Ask permission before reusing their reaction.

## Rebuild privately

Run these commands from the repository root with Node.js 20 or later, npm, FFmpeg with libx264 and ffprobe. The default inputs are twelve silent crops and two 48 kHz stereo effects mixes in `media/`. They preserve the original social edits even as the feature changes. The clips contain no music or speech.

```sh
cd social-kit/shorts
npm ci --ignore-scripts
npm run render
npm run check
```

The renderer writes four files in export/. Temporary pictures go into work/. Set SHORT_OUT to put the exports in a different folder. To inspect a text change quickly, use `node render.mjs proof reuse` after a render. Omit `reuse` after changing the cuts. Individual names are accepted, for example `node render.mjs four-names`. Run `node audit.mjs four-names` for that export.

The cut list in compose.mjs uses the original film at 24 frames per second. The timed captions and end card are in render.mjs. Delivery is 1080 × 1920 at 30 frames per second, H.264 video with stereo AAC. The audit checks all 480 frames per short, timestamps, cover size, loudness, maximum level and file size. Compare the review sheets in work/ with the final phone preview. Check the right-side controls, the caption area and the profile crop before posting.

To recut from the [current film](../../docs/TRAILER.md), restore the MP4 in the repository root first. Then, from this folder, run `SPARROW_MASTER=../../Sparrow-4K.mp4 SHORT_OUT=work/alternate npm run render`. Check the new convoy and rabbit shots and adjust crop positions as needed. Omit the override to use the original crops again.
