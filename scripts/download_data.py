"""Download monthly processed DB stop data from Hugging Face (CC BY 4.0, Deutsche Bahn).

Usage: python scripts/download_data.py 2024-10 2024-11 2024-12
From 2024-07 to 2025-10 the data covers the ~100 biggest stations; later months cover all stations.
"""
import sys
from pathlib import Path

from huggingface_hub import hf_hub_download

OUT = Path(__file__).resolve().parents[1] / "data" / "raw"


def main(months: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for month in months:
        path = hf_hub_download(
            repo_id="piebro/deutsche-bahn-data",
            repo_type="dataset",
            filename=f"monthly_processed_data/data-{month}.parquet",
            local_dir=OUT.parent / "hf",
        )
        target = OUT / f"data-{month}.parquet"
        target.unlink(missing_ok=True)
        target.symlink_to(Path(path).resolve())
        print(f"{month}: {target}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
