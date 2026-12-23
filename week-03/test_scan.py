"""Week 3: exercise the same Git range scan in an isolated, disposable repo."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def check(binary, config, root):
    repo = root / "demo"
    repo.mkdir()

    def git(*args):
        return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Lab test")
    git("config", "user.email", "lab@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("commit", "--allow-empty", "-qm", "Baseline")
    rows = ["### E2 - Isolated tests", "| Case | Expected | Actual | Findings |",
            "|---|---:|---:|---:|"]
    cases = [("Dummy", "LAB_ONLY_" + "A1" * 10, 10), ("Clean", "MODE=demo", 0)]
    for case, value, expected in cases:
        before = git("rev-parse", "HEAD")
        (repo / "demo.env").write_text(value + "\n", encoding="utf-8")
        git("add", "demo.env")
        git("commit", "-qm", case)
        tip = git("rev-parse", "HEAD")
        report = root / (case + ".json")
        rc = subprocess.run([
            binary, "git", ".", "--log-opts=" + before + ".." + tip + " --diff-merges=first-parent",
            "--config", config, "--redact", "--exit-code", "10", "--no-banner",
            "--report-format", "json", "--report-path", str(report)
        ], cwd=repo).returncode
        if rc != expected:
            raise RuntimeError(f"{case}: expected {expected}, got {rc}")
        hits = json.loads(report.read_text(encoding="utf-8")) or []
        if expected == 10:
            if len(hits) != 1 or (hits[0]["RuleID"], hits[0]["File"], hits[0]["Commit"]) != (
                    "week2-dummy", "demo.env", tip):
                raise RuntimeError("Expected one week2-dummy finding at demo.env in the new commit")
        elif hits:
            raise RuntimeError("Unexpected finding in clean commit")
        print(f"PASS {case}: expected={expected}, actual={rc}, findings={len(hits)}")
        rows.append(f"| {case} | {expected} | {rc} | {len(hits)} |")

    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as out:
            out.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        check(str(Path(sys.argv[1]).resolve()), str(Path(sys.argv[2]).resolve()), Path(tmp))
