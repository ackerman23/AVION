from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
ENGINEERING = ROOT / "docs" / "engineering"
DOC_CONTROL = re.compile(r"^> Document ID: (AVION-[A-Z0-9-]+-\d{3})", re.MULTILINE)
MARKDOWN_LINK = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def fail(errors: list[str], message: str) -> None:
    errors.append(message)


def main() -> int:
    errors: list[str] = []

    documents = sorted(ENGINEERING.glob("*.md"))
    if len(documents) < 19:
        fail(errors, f"Expected at least 19 engineering documents, found {len(documents)}")

    document_ids: dict[str, Path] = {}
    for path in documents:
        text = path.read_text(encoding="utf-8")
        matches = DOC_CONTROL.findall(text)
        if len(matches) != 1:
            fail(errors, f"{path.relative_to(ROOT)}: expected exactly one document-control ID")
            continue

        document_id = matches[0]
        if document_id in document_ids:
            fail(
                errors,
                f"{document_id}: duplicate document ID in "
                f"{document_ids[document_id].relative_to(ROOT)} and {path.relative_to(ROOT)}",
            )
        else:
            document_ids[document_id] = path

        for field in ("Revision:", "Status:", "Owner:", "Effective date:", "Change authority:"):
            if field not in text:
                fail(errors, f"{path.relative_to(ROOT)}: missing document-control field {field}")

        for target in MARKDOWN_LINK.findall(text):
            if re.match(r"(https?://|mailto:|#)", target):
                continue
            clean_target = target.split("#", 1)[0]
            if not clean_target:
                continue
            resolved = (path.parent / clean_target).resolve()
            if not resolved.exists():
                fail(
                    errors,
                    f"{path.relative_to(ROOT)}: broken internal link to {target}",
                )

    rtm = ENGINEERING / "AVION-RTM-001-traceability-matrix.md"
    if rtm.exists():
        rtm_text = rtm.read_text(encoding="utf-8")
        for requirement_id in re.findall(r"AV-SYS-\d{3}", rtm_text):
            source_count = sum(
                1
                for path in documents
                if requirement_id in path.read_text(encoding="utf-8")
            )
            if source_count < 2:
                fail(errors, f"{requirement_id}: absent from source documents beyond RTM")

    if errors:
        print("AVION baseline check FAILED")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"AVION baseline check passed: {len(documents)} engineering documents")
    return 0


if __name__ == "__main__":
    sys.exit(main())
