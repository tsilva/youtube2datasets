from __future__ import annotations

from pathlib import Path

from datasets import DatasetDict, Image, load_dataset
from huggingface_hub import HfApi


def load_prepared_dataset(dataset_dir: Path) -> DatasetDict:
    """Attach the encoded frames to their metadata without decoding them."""
    root = dataset_dir.resolve(strict=True)
    metadata = {}
    for path in sorted(root.glob("*/metadata.jsonl")):
        if path.resolve() != path or not path.is_file():
            raise ValueError(f"Expected local split metadata: {path}")
        metadata[path.parent.name] = str(path)
    if not metadata:
        raise ValueError("No prepared splits with metadata.jsonl found")

    splits = DatasetDict()
    for name, path in metadata.items():
        # Read each split independently so optional source and tag columns survive.
        rows = load_dataset("json", data_files={name: path}, split=name)
        images = root / name / "images"
        files = []
        for relative in rows["file_name"]:
            frame = root / name / relative
            if (
                Path(relative).is_absolute()
                or frame.parent != images
                or frame.resolve() != frame
                or not frame.is_file()
                or frame.suffix.lower() != ".webp"
            ):
                raise ValueError(f"Expected a local WebP frame in {images}")
            files.append(str(frame))
        # Arrow casts paths to the standard Image storage type. The Hub writer
        # embeds each file in its Parquet shard and strips local directories.
        rows = rows.remove_columns("file_name").add_column("image", files)
        splits[name] = rows.cast_column("image", Image())
    return splits


def upload_imagefolder_dataset(
    dataset_dir: Path,
    repo_id: str,
    private: bool = False,
    token: str | None = None,
    max_shard_size: str = "500MB",
) -> None:
    dataset = load_prepared_dataset(dataset_dir)
    dataset.push_to_hub(
        repo_id,
        private=private,
        token=token,
        max_shard_size=max_shard_size,
    )


def dataset_repo_exists(repo_id: str, token: str | None = None) -> bool:
    api = HfApi(token=token)
    return api.repo_exists(repo_id=repo_id, repo_type="dataset")
