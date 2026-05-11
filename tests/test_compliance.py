"""OWASP coverage matrix and EU AI Act Annex IV evidence pack."""
from pathlib import Path

from shadowaudit.assessment.eu_ai_act import generate_evidence_pack
from shadowaudit.assessment.owasp import get_coverage_matrix, get_coverage_summary
from shadowaudit.assessment.scanner import scan_assessment


def test_owasp_matrix_has_all_ten():
    matrix = get_coverage_matrix()
    # OWASP Agentic Top 10 — must list at least 10 risks.
    assert len(matrix) >= 10


def test_owasp_summary_returns_counts():
    summary = get_coverage_summary()
    # Summary should report at least one of: covered, partial, none keys.
    assert any(k in summary for k in ("covered", "partial", "none", "total"))


def test_eu_ai_act_evidence_pack(tmp_path: Path):
    # Build assessment data by scanning the showcase source itself.
    src_dir = Path(__file__).resolve().parent.parent / "src"
    data = scan_assessment(src_dir)

    pack = generate_evidence_pack(data, system_name="ShadowAudit Showcase Agent")
    assert pack.system_name == "ShadowAudit Showcase Agent"

    # Serialise to both formats.
    json_path = tmp_path / "evidence.json"
    html_path = tmp_path / "evidence.html"
    pack.write_json(json_path)
    pack.write_html(html_path)
    assert json_path.exists() and json_path.stat().st_size > 0
    assert html_path.exists() and html_path.stat().st_size > 0
