import pytest

from ppit.cli import main
from ppit.pilot_kit import TEMPLATES, copy_templates


def test_templates_are_copied(tmp_path):
    written = copy_templates(tmp_path / "pilot")
    assert [p.name for p in written] == TEMPLATES
    for path in written:
        assert path.read_text(encoding="utf-8").startswith("# ")


def test_a_completed_kit_is_not_overwritten(tmp_path):
    out = tmp_path / "pilot"
    copy_templates(out)
    plan = out / "01_pilot_plan.md"
    plan.write_text("our completed plan", encoding="utf-8")

    with pytest.raises(ValueError, match="already contains"):
        copy_templates(out)
    assert plan.read_text(encoding="utf-8") == "our completed plan"
    assert main(["pilot-kit", "--out", str(out)]) == 2

    copy_templates(out, overwrite=True)
    assert plan.read_text(encoding="utf-8").startswith("# 1. Pilot plan")


def test_templates_state_their_limits(tmp_path):
    out = tmp_path / "pilot"
    assert main(["pilot-kit", "--out", str(out)]) == 0
    readme = (out / "README.md").read_text(encoding="utf-8")
    assert "is not an approved pilot" in readme
    disclosure = (out / "04_disclosure_authorization.md").read_text(encoding="utf-8")
    assert "Default: nothing is public." in disclosure
    results = (out / "03_results_report.md").read_text(encoding="utf-8")
    assert "screening leads" in results
