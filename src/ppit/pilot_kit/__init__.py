"""Pilot Evaluation and Reviewer Report Kit.

Templates for planning and reporting a pilot evaluation of the toolkit. A
template is preparation. It is not an approved pilot and is not evidence that
any institution has adopted or evaluated the toolkit.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path

TEMPLATES = [
    "README.md",
    "01_pilot_plan.md",
    "02_review_capacity_and_measures.md",
    "03_results_report.md",
    "04_disclosure_authorization.md",
]


def copy_templates(out_dir: str | Path, overwrite: bool = False) -> list[Path]:
    """Copy the blank templates into ``out_dir``.

    Existing files are left alone unless ``overwrite`` is true, so a kit that
    has been filled in is never replaced by accident.
    """
    out = Path(out_dir)
    existing = [name for name in TEMPLATES if (out / name).exists()]
    if existing and not overwrite:
        raise ValueError(
            f"{out.as_posix()} already contains {', '.join(existing)}. "
            "Choose another directory, or pass --force to replace these files with blank templates."
        )
    out.mkdir(parents=True, exist_ok=True)
    source = resources.files("ppit.pilot_kit") / "templates"
    written = []
    for name in TEMPLATES:
        target = out / name
        target.write_bytes((source / name).read_bytes())
        written.append(target)
    return written
