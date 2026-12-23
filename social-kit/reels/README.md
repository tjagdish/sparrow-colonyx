# Two vertical films for Sparrow

You can post either film on its own. Each MP4 contains the full sound mix, story text, title and author credit. The matching JPEG is the cover. Both are 1080 × 1920 in portrait format.

| Film | Use this file | Length | Cover |
| --- | --- | --- | --- |
| One way | `one-way.mp4` | 15 seconds | `one-way.jpg` |
| The silence | `silence.mp4` | 12 seconds | `silence.jpg` |

Start with **One way** if you want a conversation. **The silence** gives readers a taste of living inside Sparrow. The gallery offers the finished files and suggested captions. [The posting notes](research.md) explain what to try next.

## One way

Smoke rises above a flooded city. A spacecraft turns over the edge of Earth. The lettering clears as the engines lift the transporter, then a question appears in the opening beside it.

> You have a seat on a flight off Earth. The person you love is staying. There’s no going back. Would you go?

Suggested caption

> You have a seat on a one-way flight off Earth. The person you love is staying. Do you board?
>
> Sparrow by Dan English · Book one of ColonyX
>
> #BookTok #ScienceFiction #SpaceBooks

Cover description

> A rocket climbs through the clouds past a pale sun. Beside it are the words “Would you go?”

## The silence

A blue reactor glows underwater. The camera descends an elevator shaft. One by one, lights shut off down a long hallway. The ventilation noise cuts out. Blue emergency strips light the floor.

> Three years underground. Every night, the vents hum you to sleep. This morning, silence.

Suggested caption

> Three years underground and you’ve learned to sleep through the hum of the air vents. Then one morning the hum stops. How long would it take you to notice?
>
> Sparrow by Dan English · Book one of ColonyX
>
> #BookTok #SciFiBooks #DystopianFiction

Cover description

> A blue reactor glows at the bottom of a pool. The words read “Three years underground.”

Both films close on the Sparrow emblem, the title, “A ColonyX Novel” and “Dan English.” The story text is written for these videos. It paraphrases an experience or asks the reader to imagine a choice. It should be shared as promotional copy, outside quotation marks.

## Make another edit

Run these commands from the repository root with Node.js 20 or newer, npm, FFmpeg with libx264, and ffprobe. Dependency installation needs internet access. The renderer then works locally.

```sh
cd social-kit/reels
npm ci --ignore-scripts
npm run render
```

The results go to `export/` and overwrite matching names in that directory. To review another version without changing these exports, set `REEL_OUT` to an empty folder. Relative output paths start at `social-kit/reels/`.

```sh
REEL_OUT=proofs npm run proof
REEL_OUT=variant node render.mjs one-way
REEL_OUT=variant node render.mjs silence
```

The `recipes` object in `render.mjs` controls the captions, cover and credits. Each cue gives the first frame, end frame, vertical center, type size, lines, shading strength, delay between lines and an optional style. The first frame counts as zero. The end frame belongs to the next cue.

- To test a stronger opening, edit the first cue and leave the rest intact. If you change the question, check the cover and suggested caption too.
- For a different scene, replace the corresponding text-free picture track. Use the same duration and 30 fps with square pixels. A full replacement should keep the final fade into the book artwork.
- The WAV files are separate 48 kHz stereo effects mixes. They came from the film’s original effects track, including relay clicks, circulating air, water and engines. No score or speech is present.
- The renderer reads `site/fonts/{dm,news}.woff2` and `site/media/{bird.webp,wordmark.webp,dawn.jpg,stars.webp}`. Set `SPARROW_SITE` to another site folder if you move the recipe.
- Keep the social files in the author kit. Review the MP4 and its cover before replacing any gallery assets. A social edit is independent of the reader website and the full trailer.

## Checking the result

The renderer verifies frame counts, size, format and audio length. Watch at phone size with sound, then again on mute. Confirm that the platform preview leaves the lettering clear of the controls.

Both supplied exports decoded fully at 30 fps with stereo AAC. The levels measured approximately −16 LUFS. **The silence** deliberately goes almost black for a third of a second as the main lights fail. Its audio drops out from about 6.8 to 8.6 seconds. Let that pause stand.
