from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from urllib.request import urlretrieve


BIRDS_COMMIT = "67ad4435c5329abde65afc16e30d725cd5f2653c"
BIRDS_ROOT = (
    "https://raw.githubusercontent.com/"
    "BIRDSOpenSource/EPS_dataset"
)
WORKBOOKS = ("UGUISU.xlsx", "RAAVANA.xlsx", "NEPALISAT.xlsx", "TSURU.xlsx")
EXPECTED_SHA256 = {
    "UGUISU.xlsx": "4eac4d50e584ac96ba94936b6cd6fe6140b3ab862153b87408bd6911ca88c140",
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def populate(destination: Path, satellites: tuple[str, ...]) -> None:
    commit_directory = destination / BIRDS_COMMIT
    commit_directory.mkdir(parents=True, exist_ok=True)

    for name in ("README.md", "LICENSE"):
        target = commit_directory / name
        if not target.exists():
            urlretrieve(f"{BIRDS_ROOT}/{BIRDS_COMMIT}/{name}", target)

    selected = set(satellites)
    for workbook in WORKBOOKS:
        satellite = workbook.removesuffix(".xlsx")
        if selected and satellite not in selected:
            continue

        target = commit_directory / workbook
        if not target.exists():
            urlretrieve(
                f"{BIRDS_ROOT}/{BIRDS_COMMIT}/{workbook}",
                target,
            )
        actual = sha256(target)
        expected = EXPECTED_SHA256.get(workbook)
        if expected is not None and actual != expected:
            raise ValueError(
                f"{workbook} SHA-256 mismatch: expected {expected}, got {actual}"
            )
        print(f"{workbook} sha256={actual}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Download pinned, read-only BIRDS EPS workbooks"
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=Path("data/raw/birds"),
    )
    parser.add_argument(
        "--satellite",
        action="append",
        choices=("UGUISU", "RAAVANA", "NEPALISAT", "TSURU"),
    )
    args = parser.parse_args()

    populate(args.data_dir, tuple(args.satellite or ()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
