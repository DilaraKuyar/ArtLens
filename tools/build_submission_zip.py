"""Build the clean COMP 4360 final submission zip: FinalProject_<GroupName>.zip.

Includes src/, app.py, backend/, tools/, tests/, requirements.txt, README.md,
and (when exported) report.pdf and presentation.pdf.
Excludes .venv/, .git/, data/, models/, __pycache__/, .pytest_cache/, and .DS_Store.

Usage:
    python tools/build_submission_zip.py --group ArtLens
"""

import argparse
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent.parent
INCLUDE_DIRS = ("src", "backend", "tools", "tests", "notebooks")
INCLUDE_FILES = ("app.py", "requirements.txt", "README.md", "docs/report.md", "docs/presentation.md")
EXCLUDE_PARTS = {"__pycache__", ".pytest_cache", ".venv", ".git", "data", "models"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo"}


def _should_skip(path: Path) -> bool:
    if path.name == ".DS_Store":
        return True
    if path.suffix in EXCLUDE_SUFFIXES:
        return True
    return any(part in EXCLUDE_PARTS for part in path.parts)


def build_zip(
    group_name: str = "ArtLens",
    report_pdf: Path | None = None,
    presentation_pdf: Path | None = None,
    output_dir: Path | None = None,
) -> Path:
    out_dir = (output_dir or ROOT).resolve()
    zip_path = out_dir / f"FinalProject_{group_name}.zip"

    files_to_pack: list[tuple[Path, str]] = []
    for rel in INCLUDE_FILES:
        p = ROOT / rel
        if p.is_file():
            files_to_pack.append((p, rel))

    for d in INCLUDE_DIRS:
        base = ROOT / d
        if not base.is_dir():
            continue
        for p in sorted(base.rglob("*")):
            if p.is_file() and not _should_skip(p.relative_to(ROOT)):
                files_to_pack.append((p, str(p.relative_to(ROOT))))

    # Optional exported PDFs at archive root per syllabus: src/, report.pdf, presentation.pdf
    for arcname, custom in (("report.pdf", report_pdf), ("presentation.pdf", presentation_pdf)):
        candidates = [custom] if custom is not None else [ROOT / arcname, ROOT / "docs" / arcname]
        for cand in candidates:
            if cand is not None and cand.is_file():
                files_to_pack.append((cand, arcname))
                break

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for src_path, arcname in files_to_pack:
            zf.write(src_path, arcname)

    return zip_path


def main():
    parser = argparse.ArgumentParser(description="Build COMP 4360 final submission ZIP.")
    parser.add_argument("--group", default="ArtLens", help="Group name for FinalProject_<GroupName>.zip")
    parser.add_argument("--report-pdf", type=Path, default=None, help="Path to exported report.pdf")
    parser.add_argument("--presentation-pdf", type=Path, default=None, help="Path to exported presentation.pdf")
    parser.add_argument("--dry-run", action="store_true", help="List files that would be included without writing zip")
    args = parser.parse_args()

    if args.dry_run:
        count = 0
        for rel in INCLUDE_FILES:
            if (ROOT / rel).is_file():
                print(rel)
                count += 1
        for d in INCLUDE_DIRS:
            base = ROOT / d
            if base.is_dir():
                for p in sorted(base.rglob("*")):
                    if p.is_file() and not _should_skip(p.relative_to(ROOT)):
                        print(p.relative_to(ROOT))
                        count += 1
        print(f"Total code/doc files: {count}")
        return

    out = build_zip(
        group_name=args.group,
        report_pdf=args.report_pdf,
        presentation_pdf=args.presentation_pdf,
    )
    print(f"Created submission archive: {out}")


if __name__ == "__main__":
    main()
