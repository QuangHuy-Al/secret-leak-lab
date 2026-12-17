"""Git demo in its own local repository. No remote, no pushes."""
from pathlib import Path
import json
import os
import subprocess as sp
import sys

base = Path(__file__).resolve().parent
repo = base / "repo-demo"
marker = "LAB_ONLY_Q7W9E2R5T8Y3U6I4O1P0"
gl = str(base / "bin/gitleaks")
th = str(base / "bin/trufflehog")

def git(*args):
    return sp.check_output(["git", *args], text=True).strip()

def scan():
    sp.run([gl, "version"], check=True)
    sp.run([th, "--version"], check=True)
    if repo.exists():
        sys.exit("repo-demo đã tồn tại. Dùng thư mục giải nén mới để thử lại.")
    repo.mkdir()
    os.chdir(repo)
    git("init", "-q", "-b", "main")
    git("config", "user.name", "Week 2 Demo")
    git("config", "user.email", "demo@example.invalid")
    git("config", "commit.gpgsign", "false")
    git("config", "core.hooksPath", str(repo / ".git/hooks"))
    Path("demo.env").write_text("DEMO_TOKEN=" + marker + "\n")
    git("add", "demo.env")
    git("commit", "-qm", "Add dummy marker")
    git("rm", "-q", "demo.env")
    git("commit", "-qm", "Remove demo file")
    print(git("log", "--oneline"))
    print("demo.env in HEAD:", bool(git("ls-tree", "HEAD", "--", "demo.env")), flush=True)
    report = base / "scan.json"
    r = sp.run([gl, "git", ".", "--log-opts=--all", "--redact", "--no-banner",
                "--config", str(base / "lab.toml"), "--exit-code", "10",
                "--report-format", "json", "--report-path", str(report)])
    if r.returncode not in [0,10]:
        sys.exit("Gitleaks error " + str(r.returncode))
    rows = json.loads(report.read_text()) or []
    print("Gitleaks findings:", len(rows))
    for item in rows:
        print(item["RuleID"], item["File"], item["Commit"][:9])
    out = sp.check_output([th, "git", repo.as_uri(), "--no-verification", "--json"])
    checks = [json.loads(line) for line in out.splitlines() if line.strip()]
    print("TruffleHog findings:",len(checks))
    for item in checks:
        print(item.get("DetectorName"), item.get("Verified"))

def hook():
    os.chdir(repo)
    if git("status", "--porcelain"):
        sys.exit("Repo có thay đổi chưa commit. Kiểm tra git status trước.")
    (base / "pre-commit").chmod(0o755)
    git("config", "core.hooksPath", str(base))
    before = git("rev-parse","HEAD")
    Path("test.env").write_text("DEMO_TOKEN=" + marker + "\n")
    git("add","test.env")
    r = sp.run(["git","commit","-m","Try dummy marker"],stdout=sp.PIPE,
               stderr=sp.STDOUT,text=True)
    print(r.stdout)
    after = git("rev-parse","HEAD")
    print("HEAD before:",before)
    print("HEAD after: ",after)
    if not r.returncode or before != after or "BLOCKED: week2-dummy" not in r.stdout:
        sys.exit("FAIL: kiểm tra lại Gitleaks và hook.")
    Path("test.env").write_text("MODE=demo\n")
    git("add","test.env")
    print(git("commit","-m","Commit harmless setting"))
    print("Clean HEAD: ",git("rev-parse","HEAD"))

if __name__ == "__main__":
    {"scan":scan,"hook":hook}[sys.argv[1]]()
