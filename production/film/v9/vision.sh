#!/bin/zsh
set -eu
export UV_CACHE_DIR=$PWD/out/v8/uv-cache UV_PYTHON_INSTALL_DIR=$PWD/out/v8/uv-python
uv run --offline --no-project --no-config --python out/v5/bpy53/bin/python --with numpy --with opencv-python-headless python -Bu "$@"
