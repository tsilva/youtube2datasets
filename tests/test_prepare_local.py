from __future__ import annotations

import json
import subprocess
from pathlib import Path

import pytest
from datasets import Image
from datasets.table import embed_table_storage

from youtube2datasets.dataset import prepare_dataset
from youtube2datasets.hf import load_prepared_dataset
from youtube2datasets.models import PrepareConfig, SourceSpec
from youtube2datasets.timecode import parse_time_range


def test_prepare_dataset_from_local_video(tmp_path: Path) -> None:
    video_path = tmp_path / "sample.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-f",
            "lavfi",
            "-i",
            "testsrc=size=320x200:rate=25",
            "-t",
            "4",
            str(video_path),
        ],
        check=True,
    )

    output_dir = tmp_path / "dataset"
    config = PrepareConfig(
        output_dir=output_dir,
        download_dir=tmp_path / "downloads",
        split="train",
        sample_every=1.0,
        clip_start=0.0,
        clip_end=4.0,
        skip_ranges=[parse_time_range("00:00:01-00:00:02")],
        target_width=128,
        target_height=128,
        tags={"platform": "zx-spectrum"},
    )

    manifest = prepare_dataset(config, [SourceSpec(kind="file", value=str(video_path))])
    assert manifest["total_videos"] == 1
    assert manifest["total_frames"] == 3

    metadata_path = output_dir / "train" / "metadata.jsonl"
    records = [json.loads(line) for line in metadata_path.read_text(encoding="utf-8").splitlines()]
    assert len(records) == 3
    assert all(record["file_name"].endswith(".webp") for record in records)
    assert all(record["image_width"] == 128 for record in records)
    assert all(record["image_height"] == 80 for record in records)
    assert all(record["tag_platform"] == "zx-spectrum" for record in records)

    first_image = output_dir / "train" / records[0]["file_name"]
    assert first_image.exists()

    video_metadata_files = list((output_dir / "video_metadata").glob("*.json"))
    assert len(video_metadata_files) == 1

    loaded = load_prepared_dataset(output_dir)
    assert loaded["train"].num_rows == 3
    frames = loaded["train"]
    assert frames.features["image"] == Image()
    assert frames["tag_platform"][0] == "zx-spectrum"
    assert "file_name" not in frames.column_names
    embedded = frames.with_format("arrow").map(embed_table_storage, batched=True)
    for row, record in zip(embedded.data.table.to_pylist(), records, strict=True):
        image = row["image"]
        assert image["path"] == Path(record["file_name"]).name
        assert image["bytes"] == (output_dir / "train" / record["file_name"]).read_bytes()


def test_upload_rejects_external_frames(tmp_path: Path) -> None:
    split = tmp_path / "train"
    images = split / "images"
    images.mkdir(parents=True)
    outside = tmp_path / "outside.webp"
    outside.write_bytes(b"not a frame")
    (images / "linked.webp").symlink_to(outside)
    for path in ("../outside.webp", str(outside), "images/linked.webp"):
        (split / "metadata.jsonl").write_text(json.dumps({"file_name": path, "tag": "x"}))
        with pytest.raises(ValueError, match="local WebP"):
            load_prepared_dataset(tmp_path)
