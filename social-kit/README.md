# Preparing a post from Sparrow

[Open the post sheet](POSTS.md) to browse the examples, captions and descriptions without running the website.

1. Run `python3 build.py --gift`, then `python3 preview.py --gift --port 8001` from the repository root.
2. Open [the gallery](http://127.0.0.1:8001/social.html) on the same computer. Review each short film with sound and muted. Browse both albums one image at a time.
3. Choose a film or the image set and copy its suggested caption. The originals sit in [gift/](../gift/). Upload the MP4 or the numbered photographs in sequence. The ZIP is a download container.
4. Check the crop, title, caption, accessibility text, links and audio permissions in the destination app. Get the author's approval before posting.

## Beyond Earth

[Download the four widescreen images](../gift/Sparrow-Orbit.zip) or choose an individual frame on [the post sheet](POSTS.md). Each JPEG contains the 3840 × 1600 active picture from the orbital sequence. Keep the complete frame for a wide display. Check the composition carefully if a social app crops the edges. The five-photo portrait set is available separately.

## Make another version

Read [the short-film notes](reels/research.md) and [the carousel notes](gallery/research.md) before choosing a new hook. Keep the book's surprises intact. Check the opening second on a phone and leave room for the app's controls.

Use [the reel instructions](reels/README.md) to edit the short films. The [carousel script](gallery/carousel.mjs) reads the packaged UHD playlist. It includes frame numbers, crop positions and the title treatment. Work in a new review folder first. Keep final exports outside the reader site.

The website runs without these creative tools. Rebuilding the optional examples may require the additional tools named in their recipes.

To reproduce the two image sets, run the commands below in the repository root with Node 20 or newer, FFmpeg, zip and unzip installed.

```sh
node social-kit/gallery/carousel.mjs site/stream/uhd/list.m3u8 review/portrait
node social-kit/gallery/carousel.mjs site/stream/uhd/list.m3u8 review/wide --wide
```

To choose a different widescreen photograph, edit the frame number in `widescreen` and run the second command again. Frame numbers start at zero. Use 24 frames per second. Keep the new files in `review/` until you have checked the gallery descriptions against the images.
