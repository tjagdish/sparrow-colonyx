# Sparrow in portrait

[Watch the four films](https://tjagdish.github.io/sparrow-colonyx/social.html) or [save the set](../../gift/Sparrow-Reels.zip). Each folder in the ZIP contains a video, a matching cover and a text file with three caption options and a visual description. Dan can use one without posting the others.

| Film | Duration | Creative direction |
| --- | --- | --- |
| [Four names](../../gift/four-names.mp4) | 16 s | Two dates from a child’s point of view. Let the reader write Dad’s first line. |
| [Mile 208](../../gift/inside-job.mp4) | 16 s | Follow the tracks, find the buses, hear the order. Leave the instant of the blast clear. |
| [The silence](../../gift/silence.mp4) | 16 s | Cut the room tone after the question. The child’s rabbit is the last thing we see before the book. |
| [Seventeen](../../gift/one-way.mp4) | 18⅔ s | The delay Sophie wants for her birthday. The last shot returns to the city she wants to keep. |

These are promotional adaptations told from the characters’ points of view. Avoid presenting them as book excerpts. The convoy at mile 208 is carrying civilians. The earlier attack on the resupply route is a different incident.

## Make a new cut

Install Node 20 or later, FFmpeg with libx264, and unzip. From the repository root run

```sh
cd social-kit/reels
npm ci
npm run proof
npm run render
```

Add one or more file stems to work on selected films, e.g. `npm run render -- one-way`. All inputs are in this checkout. No stock accounts, manuscript, external render farm or new full-length movie render are required. Temporary frames go into `work/portrait`. Proof sheets, MP4s and cover images go to `export`. The scripts leave the gallery alone.

Use [cinema.mjs](cinema.mjs) to change the shot order, title timing, crops, book finish and four sound mixes. The shot in/out indices refer to 24 fps source frames. Cuts, captions and cover selections use a 30 fps timeline. A vertical bar creates a line break. Test the opening with the sound off, then check the blackout and the convoy blast with sound. Captions are burned in. The final files are 1080 × 1920 H.264 with 48 kHz stereo AAC.

- Film plates come from [the trailer](../../production/out/reprise/parts/) and the clean footage in [media](media/). The production score and effects are in [film/audio](../../production/film/audio/).
- Open [hardback.blend](hardback.blend) in Blender 5.3 to edit the cover reveal. Frames 0–59 run at 24 fps. The cover is packed. The binding is a visual mockup. Render to transparent 760 × 1040 PNGs named `frame-000.png` through `frame-059.png`. Run `zip -j -0 media/book.zip renders/frame-*.png` from this folder. The compositor reads that archive. To rebuild the model itself, run `python bake-book.py` in a Python environment with bpy 5.3.1. This replaces the local Blender project, so keep any edits separately.
- [tracks.cpp](tracks.cpp) builds the windblown sand shot in 3D. Its first lines give the compiler and FFmpeg commands. Copy the resulting `tracks.mp4` into `media/`. The animated route diagram is an illustration in the compositor.
- The older `render.mjs` files here and in `../shorts` are retained for reference. They reproduce the earlier edits.

## Update the handoff

Copy approved MP4 and JPEG pairs from `export` to `../../gift`. The original file stems preserve old links. Change public titles and captions in [posts.mjs](../plan/posts.mjs). From the repository root run

```sh
node social-kit/plan/build.mjs ../../review/campaign
cp review/campaign/social.{html,css,js} gift/
python3 social-kit/plan/pack.py
python3 -B verify.py --edited
python3 -B build.py --gift
```

Check the [post sheet](../POSTS.md) against any changes. Bump the shared asset version in the gallery template and builder on subsequent releases. The gift page accepts a direct link using a film’s filename without its extension after the hash, e.g. `social.html#one-way`. It waits for a tap. A reader-only build omits all of these materials.
