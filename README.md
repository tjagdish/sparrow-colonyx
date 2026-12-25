# Sparrow by Dan English

This is the complete reader website for the first ColonyX novel. It includes the trailer, the two 360° scenes, the reading guide and press downloads. The separate gift preview adds a [marketing plan](social-kit/plan/market.md), four short films, four albums, four individual posts and two Stories. All of the media travels with the repository.

[Open Sparrow on GitHub Pages](https://tjagdish.github.io/sparrow-colonyx/) · [Watch the four reels](https://tjagdish.github.io/sparrow-colonyx/social.html) · [Edit the reels](social-kit/reels/README.md) · [Social strategy](https://tjagdish.github.io/sparrow-colonyx/social.html#strategy) · [Handoff and removal instructions](docs/PUBLISH.md)

This repository is temporarily public for the author handoff. Anyone can read the files, including the film production sources and social examples. Keep credentials, reader details and real sales data outside this project.

**For Dan.** Give [this prompt](AGENT-PROMPT.md) to an agent with access to the repository. Ask to see the reader edition on a phone and computer before changing the existing site.

## Edit or render the trailer

Open [Sparrow.blend](production/Sparrow.blend) in Blender 5.3 for the full edit with three audio tracks. The [production guide](production/README.md) explains how to edit a 3D scene, rebuild the convoy blast and render the full film from source. Large scene files and simulation inputs are in the [production release](https://github.com/tjagdish/sparrow-colonyx/releases/tag/sparrow-v13-production). Leave these files out of the published site.

## Preview the website on your computer

Use Python 3.9 or later. No package installation, account, build service or media host is required after checkout. Run these commands from the repository root.

```sh
python3 verify.py
python3 build.py
python3 preview.py
```

Open [the local website](http://127.0.0.1:8000/). Press Space or tap **Play trailer** to start. Press Space to pause, F for full screen or M to mute. Choose Auto to let the player adapt, or choose 4K on a fast connection. Stop the local server with Control+C.

## Plan a month of posts

Run the following commands, then visit [the social gallery](http://127.0.0.1:8001/social.html).

```sh
python3 build.py --gift
python3 preview.py --gift --port 8001
```

[Browse the posts, captions and photos on GitHub](social-kit/POSTS.md). The gallery files stay in [gift/](gift/). The [social kit](social-kit/README.md) includes research, editable recipes and their sources. This mode writes only to `gift-preview/`. None of the scripts post to social media.

## Keep a copy of the movie

```sh
python3 restore.py
```

This reconstructs `Sparrow-4K.mp4` in the repository root. It reorders the original packets without re-encoding them and verifies the exact file against the original SHA-256. Allow about 500 MB for the MP4.

For a new cut, open the [trailer guide](docs/TRAILER.md) and [edit decision list](docs/Sparrow.edl). They identify 28 sections of the finished film, including the convoy strike, Chelsea’s rabbit and the return to Janet’s name.

## Put the reader site online

Publish **only the contents of `dist/`**. For a long-term reader launch, keep the production sources private. The default build discourages search indexing while the site is under review. The [launch guide](docs/PUBLISH.md) covers staging, search settings, domain changes and rollback. The [source notes](docs/ORIGINS.md) identify the files to edit and their origins.

| Folder | What it holds |
| --- | --- |
| [site/](site/) | Editable pages, fonts, player, press kit, panoramas and all three video streams |
| [gift/](gift/) | Preview-only files and menu changes |
| [social-kit/](social-kit/) | Research and production materials for future posts |
| [production/](production/) | Editable Blender timeline, raw environments, film source code, audio and verified asset installer |
| [master/](master/) | Original MP4 container, packet order and file inventories |
| `dist/` | Generated reader site, ready for an approved host |
| `gift-preview/` | Generated local preview including the gallery |
