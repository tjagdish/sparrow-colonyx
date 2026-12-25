# Rebuild a picture clip from its source files.

Run these commands from the folder containing `film/`, `out/` and the two rebuild scripts. The renderers use Apple Silicon, zsh, Apple Clang and Homebrew under `/opt/homebrew`. Follow `BASE.md` for the Python environments and native tools. Keep the directory layout intact.

The production scripts create Blender scenes, then combine camera renders with effects in C++. You can edit the scripts or use a saved Blender scene for the shots below.

## Try one change first.

This example rebuilds the close-up of Janet’s name at frame 1696. It needs the supplied textures and the native tools. It does not require an earlier Blender render.

```sh
python3 rebuild_layers.py --check
python3 rebuild_layers.py WI
```

Open `out/rebuild/parts/1696_WI.mp4`. The runner checks the frame count, timestamps, codec, dimensions and frame rate. It keeps the original clips in `out/reprise/parts/` intact. Each run has a new `out/rebuild/run-*/` folder for source copies, intermediates and rendered frames. A later run replaces only the selected clips in `out/rebuild/parts/`. Keep or move earlier results before making more changes.

For a text edit, change the corresponding script. Add `--redraw` to regenerate the masks with Avenir Next, Optima and Swift when needed. By default, the runner uses the supplied grayscale masks. This example changes the words above the pad and reuses the 104 clean frames.

```sh
# Edit film/reprise/cues.py first.
python3 rebuild_layers.py S13 --reuse-pad --redraw
```

Omit `--reuse-pad` to render the launch set again. The native renderers need substantial memory and disk space. The opening alone generates over 4 GB in two 16-bit passes.

## Use an edited Blender scene.

Open a file in `scenes/`. Use Blender’s Save As command to save a copy with the same name under `overrides/`. Keep both folders at the same level so relative textures resolve. Move the override aside to resume using the script for that shot. Use `python3 rebuild_layers.py --check S11` to check the convoy inputs and see which override the runner found.

| Edited file in `overrides/` | Command or effect |
| --- | --- |
| `S11.blend`, `VP.blend`, `S06.blend`, `S19.blend`, `S21.blend` | Run `python3 rebuild_layers.py VP` with the matching shot ID. The four orbital shots also export the camera from that scene. |
| `Rabbit.blend` | Run `python3 rebuild_base.py --shots S12` to supply the train. Then run `python3 rebuild_layers.py S12` to add the edited rabbit. |
| `A1.blend` | Refresh the opening plates with `python3 rebuild_base.py --shots A1`. Then run `python3 rebuild_layers.py A1`. The depth and camera passes read the same scene. |
| `S13.blend` | Run `python3 rebuild_layers.py S13 S15 S16 S17` to use the edited pad geometry across the launch. Choose a subset to rebuild fewer clips. The `--reuse-pad` flag skips the S13 geometry update for the wide shot. |

Keep the original rig names, frame ranges and collection structure. S06 and S19 use the saved hull, rings and 20 radiator segments for motion tracking. Keep the ring speed and segment parenting intact. The launch exporter reads named rocket and tower meshes at frame zero. Its C++ renderer supplies the launch cameras, shaders and exhaust. Editing a separate S15, S16 or S17 scene does not change those passes.

For other base scene overrides, follow `BASE.md`. Base renders reuse cached frames. Move earlier frames aside before rebuilding a changed scene, especially A1, so the camera and rendered images agree.

## Choose a shot by its starting frame.

Use the first four digits of a clip name to find it on the 24 fps timeline. The runner accepts the shot ID following the underscore. For each row marked “Yes”, build the same ID with `rebuild_base.py --shots` first. To change a cached base render, move its affected frames aside before running the base script again.

| Start | ID | Base required | Where to edit |
| ---: | --- | --- | --- |
| 0 | A1 | Yes | `film/rooms.py` builds the clover and dome. `v6/dome_geometry.py` exports camera poses. `v9/opening/` stabilizes the plates. `reprise/suspension.h` adds supports from local frame 173. |
| 256 | NY | No | `v6/downtown.py` and `v6/hudson.cpp` build the flooded city. `reprise/harbor.py` and `reprise/wrack.h` add smoke and floating debris. |
| 384 | S03 | Yes | `v5/escarpment.cpp` revises the desert. `v10/room.py` and `v10/cues.py` control the grade and lettering. |
| 512 | SH | Yes | `fresh.py` builds the shaft. `v10/cues.py` times the lettering. |
| 576 | S06 | No | `space.py` builds the ship. `v10/eagle.py` sets the bow camera. `v10/space.py` builds the dawn composite. |
| 668 | S07 | Yes | `under.py` builds the corridor. `v6/lines.py` times the countdown. |
| 768 | RE | Yes | `fresh.py` builds the reactor. `reprise/reactor.cpp` dims it under the caption from `v6/lines.py`. |
| 832 | FI | Yes | `depot.py` and `reprise/blast.cpp` control the fire and soot. |
| 876 | HB | Yes | `v5/fresh.py`, `v9/light.cpp` and `reprise/blast.cpp` build the storm and brake lights. |
| 920 | S11 | No | `v6/convoy.py` builds the buses. `reprise/blast.cpp` controls the roadside strike. |
| 960 | S12 | Yes | The train uses `v5/train.py`. At local frame 32, `reprise/story.cpp` cuts to the toy from `reprise/berth.py`. |
| 1024 | S14 | Yes | `v5/mineral.cpp` builds the stone. `reprise/story.cpp` casts the moving shadow and fades to black. |
| 1176 | S13 | No | `v7/launch/` builds the pad. `v9/pad.py` and `v10/clean-pad.sh` produce the clean image. `reprise/story.cpp` composites the words. |
| 1280 | S15 | No | `pad.py`, `v7/launch/export.py`, `deluge.cpp` and `portrait.cpp` control ignition, vapor and the low camera. |
| 1344 | S16 | No | The same launch set uses the tracking camera in `v7/launch/portrait.cpp`. |
| 1408 | S17 | No | `v9/ascent/ascent.h` controls the clouds. `v10/ascent.py` changes pitch and camera tracking. The runner also makes the v7 reference for the original timing check. |
| 1472 | VP | No | `aboard.py` builds the window. `v8/layers.py` and `v8/photograph.cpp` combine the lit cabin with Earth. |
| 1536 | S19 | No | `v8/layers.py` supplies foreground plates. `v9/transit/export.py` exports the ship transforms. `v10/settle.h` retimes the radiators. |
| 1600 | LP | No | `v8/ring.cpp` and `v8/loop.h` calculate the loop directly. |
| 1664 | WH | Yes | `earthly.py` builds the whale. The final cut keeps the v5 picture. |
| 1696 | WI | No | `reprise/lantern.py` changes the stone camera and lighting in `v5/mineral.cpp`. The historical ID now refers to the name on the stone. |
| 1728 | MW | Yes | `earthly.py` supplies the night sky. `v10/print.cpp` reverses and crops the camera move. |
| 1760 | SP | Yes | `flock.py` builds the birds. `v10/print.cpp` aligns the sun with the preceding light. |
| 1792 | S21 | No | `reprise/away.py` moves the camera. `reprise/journey.py` composites the ship over the loop. |
| 1920 | S22 | Yes | `last.py` supplies the original letters. `v7/finale/Credits.swift` controls the credits. `reprise/emblem.py` changes the ending after the first 191 frames. |

Source paths in the table start under `film/`. For S12, S14 and S13, edit the family dialogue together in `film/reprise/cues.py`. Add `--redraw` for those edits. The frame limits and intentional black intervals come from `film/v6/timeline.py`.

```sh
python3 rebuild_base.py --shots S12 S14
python3 rebuild_layers.py S12 S14 S13 --reuse-pad --redraw
```

## Rebuild every picture clip.

```sh
python3 rebuild_base.py --check
python3 rebuild_base.py --all
python3 rebuild_layers.py --all --check
python3 rebuild_layers.py --all
```

The first check tests the installed tools. The second checks that the earlier renders exist for the selected shots. Running `rebuild_layers.py --check` alone checks the supplied picture paths and masks before any rendering. All clips contain video only. Assembly is a separate step.

The city uses the supplied NYC building footprints and Poly Haven’s Industrial Sunset sky. The launch uses Belfast Sunset. The Earth passes use NASA’s 2016 Black Marble A1 and B1 grayscale tiles. These inputs are local. Keep the original shot files and `out/v9/site/edit.txt` together because the encoders read their timings.
