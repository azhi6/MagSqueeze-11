"""Read one MagSqueeze-11 recording with Python's standard library."""
import csv
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
CHANNELS = [f"S{i}{suffix}" for i in range(1, 5)
            for suffix in ("_X", "_Y", "_Z", "总场")]


def load_record(round_id, class_id, target_force_N, root=ROOT):
    """Return the index row and a list of 16 magnetic values per frame."""
    key = (round_id, class_id, target_force_N)
    with (root / "index.csv").open(encoding="utf-8-sig", newline="") as f:
        row = next((r for r in csv.DictReader(f)
                    if (int(r["round"]), int(r["class_id"]),
                        int(r["target_force_N"])) == key), None)
    if row is None:
        raise ValueError(f"No recording for {key}")
    with ZipFile(root / row["archive"]) as archive:
        with archive.open(row["file"]) as raw:
            with TextIOWrapper(raw, encoding="utf-8-sig", newline="") as f:
                values = [[float(frame[c]) for c in CHANNELS]
                          for frame in csv.DictReader(f)]
    return row, values


if __name__ == "__main__":
    row, x = load_record(round_id=1, class_id=1, target_force_N=10)
    print(row["file"], row["split"], row["target_force_N"], "N")
    print("Frames:", len(x), "Channels:", len(CHANNELS))
    print("Channel order:", CHANNELS)
