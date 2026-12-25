# Sparrow production files

Open [Sparrow.blend](Sparrow.blend) in Blender 5.3 to edit the 96-second trailer. It opens in the Video Sequencer with 25 finished picture clips, markers for the main story beats, and three sound tracks. All paths are relative. Keep this directory together. Use **Save As** to create your own copy next to the original.

| To change | Start here |
| --- | --- |
| Timing, ordering, fades or the sound mix | `Sparrow.blend`. The full mix is active. Mute it before enabling the separate music and effects tracks. Choose **Render → Render Animation** to export to `renders/`. |
| The greenhouse or watchtower model | [dome.blend](out/dome.blend), [tower.blend](out/tower.blend) and [tower_film.blend](out/tower_film.blend). These are the three saved environments. The shot scripts add animated cameras. |
| A light, camera, vehicle, spacecraft or other object | Install the scene files below. Save an edited copy in `overrides/` and rebuild its shot. [Camera renders](BASE.md) and [shot-by-shot instructions](REBUILD.md) show which files affect the finished picture. |
| Explosion, steam, dust, water, titles or compositing | Start with the [source map](REBUILD.md#choose-a-shot-by-its-starting-frame). The film combines Blender scenes with original Python and C++ renderers. |
| Film continuity and dialogue cues | Read the [edit guide](../docs/TRAILER.md). Frame zero is the first frame. The original cut ends at frame 2303. |

## Get the raw materials

Run all commands below from `production/`. A regular checkout includes the timeline, all 25 finished clips, the original three environment projects with their textures, the rabbit scene, the sound mix and stems, and the production code. The timeline works offline after checkout. No production files are included in a website build.

For scene rendering, install GitHub CLI and sign in with an account that can read this repository. Then run the following command. The installer downloads only missing packs, checks every file against [the manifest](packs.json) and leaves local changes intact.

```sh
python3 assets.py
```

The [production release](https://github.com/tjagdish/sparrow-colonyx/releases/tag/sparrow-v13-production) contains five ZIPs totaling 2.77 GB. It adds about 4.74 GB after extraction. If you downloaded the ZIPs in a browser, use `python3 assets.py --local /path/to/downloads`. For a fully unpacked offline copy, use `python3 assets.py --check`. No Git LFS setup is required.

| Pack | Contents |
| --- | --- |
| scenes | 24 additional Blender shot projects. Together with the rabbit there are 25. |
| textures | Terrain, cover artwork, material scans, celestial maps and remaining textures. |
| plates | Earlier lighting and picture inputs, title masks, storm backgrounds, city coordinates and camera references. |
| smoke | The 92 volumetric grids for the aircraft fire and convoy. |
| pad | 104 clean launch frames. Use `--reuse-pad` for lettering changes. A full rebuild regenerates this shot. |

## Change the convoy shot

1. Follow [the Mac setup](BASE.md#set-up-an-apple-silicon-mac). This installs the two Python environments and the native build tools.
2. Open `scenes/S11.blend`. Adjust the convoy, the camera or the light. Save as `overrides/S11.blend` with relative paths. Keep the same object names and 40-frame range.
3. Render a small proof. The Python renderer restores the animated gas volume from the supplied grids. The preview shows the camera layer. The final compositor adds the flash, debris and pressure wave.

```sh
out/v5/bpy53/bin/python render_scene.py S11 renders/convoy-test 15 16 --width 768 --samples 4
```

4. For changes to those final effects, edit `film/reprise/blast.cpp`. The flash occurs at local frame 10, or film frame 930. Rebuild the shot and put it back into a new movie.

```sh
python3 rebuild_layers.py S11
python3 movie.py renders/Sparrow-convoy.mp4 --only S11
```

5. To open a new timeline using the replacement shots, run `out/v5/bpy53/bin/python timeline.py My-edit.blend --rebuilt`. This creates a fresh timeline at the original cut points. In a timeline you have already recut, replace the relevant strip manually to preserve those edits.

The shots were built by scripts. The saved shot projects are editable exports of those setups. Some are earlier geometry studies. In particular, the released city, stone, aperture and launch effects use custom renderers. Use the source map for those shots. A native viewport alone cannot show every layer of the final picture.

## Rebuild all 96 seconds

First make a working copy. Use the Apple Silicon setup above, install the five packs and check the source files. A full build runs CPU Cycles and native renderers for many hours and creates large intermediate files. Run it on a machine with ample free disk space. The supplied environments, terrain, credits and simulation grids are inputs. See [the base build](BASE.md) for regeneration of the environment models and grids.

```sh
python3 assets.py --check
python3 rebuild_base.py --check
python3 rebuild_layers.py --check
python3 movie.py renders/Sparrow-new.mp4 --from-source
```

The last command runs both render stages and requires 25 newly assembled picture clips. Camera renders can resume from existing frames. For a clean run, use a new checkout. For later revisions, move the affected frame directories aside as described in [BASE.md](BASE.md). Use a fresh output filename on each run. The full build uses the original sound unless you pass `--mix path/to/your-96-second.wav`.

To assemble the original finished clips without regenerating geometry, run `python3 movie.py renders/Sparrow-reference.mp4`. To include every available replacement in `out/rebuild/parts/`, add `--rebuilt`. These two commands need only Python 3.9+, FFmpeg and ffprobe. They leave the reader site, adaptive streams and original master untouched.

The Blender timeline exports standard H.264/AAC. The film assembler can copy the original encoded packets without another compression pass. Different versions of Blender, FFmpeg and native libraries can produce small rendering differences. Check the new film before updating any public media.
