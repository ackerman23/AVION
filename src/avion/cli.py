"""AVION command-line smoke path."""

import sys
from typing import List, Optional


def main(argv: Optional[List[str]] = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if arguments and arguments != ["info"]:
        print("Usage: avion [info]")
        return 2

    print("AVION 0.1.0")
    print("Mode: ground-first, advisory-only, read-only data inputs")
    print("Core: mission-agnostic")
    print("Reference plugin slot: EPS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

