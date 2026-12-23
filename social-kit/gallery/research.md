# A last look at Earth

Five stills from the *Sparrow* trailer make one photo post. The first four images work on their own. The last pairs the night sky with the film’s title and author credit. The sequence follows a journey from a flooded city to the desert, then to liftoff. The final image looks back at something small enough to miss.

## Use the set

1. In the gift gallery, open **A last look at Earth**. Save all five photos and unzip the downloaded file. To share just one, choose **Save this photo**.
2. On Instagram, create one post and select the five numbered photos in order. Keep the portrait crop. On Facebook, select the files together for a single photo post and check how the preview arranges them. If the grid hides key details, one photo and a short caption also work.
3. Choose **Copy caption**, then adjust it to sound like you. The first line asks readers to choose a place. Consider adding the specific place you would pick and why.
4. Add the matching alt text to each photograph where available. **Copy alt text** updates as you move through the gallery. Confirm the final slide still shows the title and author in the preview. Publish only when you are ready.

For a reel, use **Download reel** for the movie and **Save cover** for its matching portrait thumbnail.

The images are computer-rendered scenes set in the future. Keep the fictional context with the New York image if you post it separately. The gallery saves files locally and copies text. It does not publish or connect to any social account.

## Why use both photos and video?

[Buffer’s 2026 engagement analysis](https://buffer.com/resources/state-of-social-media-engagement-2026/) found higher engagement per person reached for Instagram carousels than reels in its sample. An earlier analysis on the same page found reels tended to reach more people. These were observational samples across many accounts. They cannot predict results for an individual author. The two reels offer a first encounter with the premise. The photos let a reader linger and answer a specific question.

[BookBub’s author examples](https://insights.bookbub.com/creative-ways-authors-announced-book-launch/) show how fiction writers can invite readers into a particular setting or character’s predicament before asking for a purchase. The flooded street and the inhabited desert give that story a concrete setting without revealing the ending. [Instagram’s explanation of how carousels resurface](https://www.socialmediatoday.com/news/ig-chief-recommends-posting-carousels-improve-reach/730232/) suggests some readers may encounter the second slide first. The domes frame a second entrance to the story.

[Buffer’s image guide](https://buffer.com/free-tools/image-resizer/instagram) lists 1080 × 1350 as a portrait post size. A consistent 4:5 crop across the set keeps the horizon, bus and lettering within the frame. [Meta’s Facebook guidance on original work](https://about.fb.com/news/2026/03/rewarding-original-creators-on-facebook/) favors creator-produced material. This set uses the original trailer throughout. [Meta’s overview of photo descriptions](https://about.fb.com/news/2021/01/using-ai-to-improve-photo-descriptions-for-blind-and-visually-impaired-people/) and [W3C image guidance](https://www.w3.org/WAI/WCAG22/Techniques/html/H37.html) informed the slide-specific descriptions, including the lettering in the final picture.

Try the reels and the carousel on different days. After seven days, compare non-follower reach and watch time for each reel, then saves, shares and substantive replies per person reached for the carousel. Compare each format to the author’s own recent work. For a follow-up, change one element, such as the first question, and see whether readers answer in more detail.

## Make another set

From the repository root, use Node 20 or later, FFmpeg, zip and unzip. The script reads only the bundled local 24 fps UHD stream. It needs no network or account access. Choose an empty output folder. The script replaces files with matching names in that folder.

```sh
node social-kit/gallery/carousel.mjs site/stream/uhd/list.m3u8 review/photos
```

Edit the five entries in the **frames** array in carousel.mjs. Each holds a zero-based frame number, the left edge of a 1280 × 1600 crop and a file name. The script removes the letterbox bars, uses the active picture at row 280 and scales the crop to a 1080 × 1350 JPEG. The first slide has a contrast correction for the smoke. The fifth adds the actual title sequence over the upper sky. Adjust or omit both treatments if you change those shots.

| Photo | Frame | Crop left | Subject |
| --- | ---: | ---: | --- |
| 01 | 379 | 808 | Manhattan |
| 02 | 394 | 1450 | New Mexico |
| 03 | 915 | 1450 | Convoy |
| 04 | 1364 | 1292 | Liftoff |
| 05 | 1745 | 1030 | Night sky with title from frame 2100 |

Review each photo on a phone. Check the first two images separately, inspect the lettering at full resolution and confirm the ZIP contains exactly the same five JPEGs. If the filenames, number of photos or narrative change, update the gift gallery’s social.html and social.js, including alt text and the preview caption. Keep the gallery and social assets outside the reader website.
