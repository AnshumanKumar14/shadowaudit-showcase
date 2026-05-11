"""ShadowAudit CLI commands actually exit 0 against this project."""
import subprocess
import sys
from pathlib import Path


SHOWCASE_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = SHOWCASE_ROOT / "src"


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd, capture_output=True, text=True, cwd=cwd or SHOWCASE_ROOT,
    )


def test_shadowaudit_version_command():
    proc = _run([sys.executable, "-m", "shadowaudit.cli", "--version"])
    assert proc.returncode == 0
    assert "shadowaudit" in proc.stdout.lower() or "shadowaudit" in proc.stderr.lower()


def test_shadowaudit_check_scans_showcase():
    proc = _run([sys.executable, "-m", "shadowaudit.cli", "check", str(SRC_DIR)])
    assert proc.returncode in (0, 1), proc.stderr   # 0 clean, 1 if findings


def test_shadowaudit_owasp_command():
    proc = _run([sys.executable, "-m", "shadowaudit.cli", "owasp"])
    assert proc.returncode == 0


def test_shadowaudit_verify_on_generated_log(tmp_path):
    # Build an audit log via the Python API, then verify with the CLI.
    from shadowaudit import Gate
    from shadowaudit.core.audit import AuditLogger
    db = tmp_path / "audit.db"
    audit = AuditLogger(db_path=db)
    g = Gate(audit_logger=audit, taxonomy_path="financial")
    for i in range(3):
        g.evaluate(f"a{i}", "balance", "balance_inquiry", {"i": i})

    proc = _run([sys.executable, "-m", "shadowaudit.cli", "verify", "--audit-log", str(db)])
    assert proc.returncode == 0


def test_shadowaudit_tune_on_generated_log(tmp_path):
    from shadowaudit import Gate
    from shadowaudit.core.audit import AuditLogger
    db = tmp_path / "audit.db"
    audit = AuditLogger(db_path=db)
    g = Gate(audit_logger=audit, taxonomy_path="financial")
    for i in range(5):
        g.evaluate("a1", "balance", "balance_inquiry", {"i": i})
    proc = _run([sys.executable, "-m", "shadowaudit.cli", "tune", "--audit-log", str(db)])
    assert proc.returncode == 0
