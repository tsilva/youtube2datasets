<p align="center">
  <img src="https://raw.githubusercontent.com/tsilva/youtube2datasets/main/logo.png" alt="youtube2datasets" width="280" />
  <br />
  <!-- repo-tagline:start -->
  <strong>🎞️ Turn videos into Hugging Face-ready image datasets 🎞️</strong>
  <!-- repo-tagline:end -->
</p>

<p align="center">
  <a href="https://github.com/tsilva/youtube2datasets/actions/workflows/ci.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/tsilva/youtube2datasets/ci.yml?branch=main&amp;label=CI" alt="CI workflow status on main" /></a>
  <a href="https://github.com/tsilva/youtube2datasets/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/Python-%E2%89%A53.11-blue" alt="Python 3.11 or newer" /></a>
  <a href="https://github.com/tsilva/youtube2datasets/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue" alt="MIT license" /></a>
</p>

Turn local videos, YouTube links or playlists into image datasets for Hugging Face. The CLI samples frames at regular intervals and saves lossless WebP images with `imagefolder` metadata.

## Sample a local video

Use Python 3.11 or later, uv, `ffprobe` and an FFmpeg build with the `libwebp` encoder. Check that `ffmpeg -encoders` lists `libwebp` before you start.

Choose a short clip you own and a **new output directory**. Reusing an output path replaces the selected split, video metadata and manifest even without `--overwrite`.

```sh
git clone https://github.com/tsilva/youtube2datasets.git
cd youtube2datasets
uv sync --extra dev
uv run youtube2datasets prepare --video-file /path/to/clip.mp4 --sample-every 2 --output-dir ./out
```

This samples one frame every two seconds. Check `out/train/images/` and `out/train/metadata.jsonl` against `out/manifest.json`. This step keeps the dataset local.

[YouTube sources, playlist planning, resize options and uploads](https://github.com/tsilva/youtube2datasets/blob/main/docs/guide.md)

## License

[MIT License](https://github.com/tsilva/youtube2datasets/blob/main/LICENSE).
