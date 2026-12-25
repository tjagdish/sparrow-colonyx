# Rebuild the camera renders for Sparrow.

Use this guide to change geometry, materials, lighting or camera motion. The supplied movie clips already contain the finished picture. You can edit those clips without installing the rendering tools.

Work in a copy of the project. Keep `film/`, `model/`, `site/` and `out/` together. Extract the texture, smoke and plate archives here before running the checks.

## Set up an Apple Silicon Mac.

The build scripts use Apple Clang, zsh and Homebrew under `/opt/homebrew`. Install the Xcode Command Line Tools if needed. Run these commands in the production folder containing `rebuild_base.py`. Keep Homebrew on your path.

```sh
brew install uv libomp jpeg-turbo libpng ffmpeg
uv venv --python 3.11 out/venv
uv pip install --python out/venv/bin/python numpy==1.26.4 scipy==1.17.1 pillow==13.0.0 soundfile==0.14.0
uv venv --python 3.13 out/v5/bpy53
uv pip install --python out/v5/bpy53/bin/python bpy==5.3.1 numpy==2.5.5 scipy==1.18.1 pillow==13.0.0 soundfile==0.14.0
python3 rebuild_base.py --check
```

The first environment handles numerical work and grading. The second runs Blender through its Python module. To use existing environments, set `SPARROW_PY` and `SPARROW_PY53` to the absolute paths of their Python executables.

Early production used Blender 5.0.1. That version crashed on import during the handoff test. The rebuild uses Blender 5.3.1 and CPU Cycles for all Blender shots. Lighting, sampling and noise may vary from the retained clips. Use the supplied picture clips when exact reproduction matters.

## Use your own Blender edits.

1. Open `scenes/S12.blend` in Blender 5.3. Edit the train, lights or camera.
2. Choose **File → Save As**. Save `overrides/S12.blend` alongside the `scenes` folder. Keep **Remap Relative** on.
3. Run `python3 rebuild_base.py --proof S12 21`. Check `out/v5/qc/S12/0021.png`.
4. Move any existing `out/v5/render/S12/` folder aside. Run `python3 rebuild_base.py --shots S12`, then `python3 rebuild_layers.py S12`.
5. Check `out/rebuild/parts/0960_S12.mp4`. The final edit cuts from the train to the rabbit at local frame 32.

This also works for A1, SH, S03, S07, RE, FI, WH, MW, SP, S22 and HB. Keep each shot ID and frame range intact. The renderer loads the matching override with embedded scripts disabled. It preserves your scene edits and applies the production image dimensions. Remove the override from that folder to return to the scripted scene. Move the affected cached outputs aside before switching versions. A preview always refreshes its requested frame.

For S03, an override preview shows the camera image before the C++ mountains. The full build still adds the mountains. HB uses the edited buses over the original storm sequence. FI reloads the smoke from the depot grids. For S03 and SP, a new camera path may require adjusting the sun glare in `film/edit.py` or `film/sun_SP.json`. For S14, edit the stone in `film/v5/mineral.cpp`.

## Test one frame first.

```sh
python3 rebuild_base.py --proof S12 21
python3 rebuild_base.py --proof S14 48
python3 rebuild_base.py --proof S22 43
```

The train and stone previews go to `out/v5/qc/S12/0021.png` and `out/v5/qc/S14/0048.png`. The title goes to `out/film/S22_look/0043.png`. Most previews use smaller frames. The scripted desert and bus previews need their matching earlier frames from `out/film/`.

## Rebuild selected shots or all base layers.

```sh
python3 rebuild_base.py --shots S12 S14
python3 rebuild_layers.py S12 S14
```

For every shot, use `python3 rebuild_base.py --all` before following [REBUILD.md](REBUILD.md). The base script produces over 6 GB of intermediate images. It keeps existing frames and clips. To repeat an edit, move the affected files aside at each stage in the table. A full base render can take hours.

| Shot | Base outputs to refresh |
| --- | --- |
| A1, SH, S07, RE, WH, MW, SP, FI, S22 | `out/film/<shot>/` contains the original-size PNGs. FI and WH also use `out/v5/parts/0832_FI.mp4` and `1664_WH.mp4`. |
| S03 | `out/film/S03/` supplies the tower and desert. `film/v5/escarpment.cpp` adds the mountains in `out/v5/render/S03/`. |
| HB | `out/film/HB/` supplies the sky sequence from frames 6 through 49. `film/v5/fresh.py` renders the buses in `out/v5/render/HB/`. The base script also writes `out/v5/parts/0876_HB.mp4`. |
| S12 | `film/v5/train.py` builds the train in `out/v5/render/S12/`. |
| S14 | `film/v5/mineral.cpp` draws the names and stone in `out/v5/render/S14/`. The earlier Blender stone has different geometry. |

The dome and tower use `out/dome.blend` and `out/tower_film.blend`. To regenerate either from its Python model, move the scene aside and run `python3 rebuild_base.py --models`. The flock script also refreshes the glare coordinates in `film/sun_SP.json`.

The depot and convoy use 48 and 44 simulation grids respectively. Keep the supplied grids for consistent smoke. To regenerate a missing set, install Numba in the first environment and move the old set aside first.

```sh
uv pip install --python out/venv/bin/python numba
python3 rebuild_base.py --sim depot
python3 rebuild_base.py --sim blast
```

The source maps include NASA imagery, USGS elevation data, NYC building footprints and Poly Haven surface textures. The lettering uses the cover artwork. The included type masks let the compositor reuse the original lettering without installing extra fonts.
