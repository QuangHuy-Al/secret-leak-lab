"""Offline drill. Operates only on a disposable repository created by this program."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

RULE = Path(__file__).resolve().parents[1] / "week-02" / "lab.toml"


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def drill(root, binary):
    repo = root / "demo"
    repo.mkdir()
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_TERMINAL_PROMPT="0", GIT_CEILING_DIRECTORIES=str(root))
    hooks = root / "empty-hooks"
    hooks.mkdir()

    def git(*args):
        return subprocess.check_output(["git", "-c", f"core.hooksPath={hooks}", *args],
                                       cwd=repo, env=env, text=True).strip()

    def guard():
        require(Path(git("rev-parse", "--show-toplevel")).resolve() == repo.resolve()
                and repo.resolve().parent == root.resolve()
                and not repo.is_symlink() and not (repo / ".git").is_symlink()
                and not git("remote"), "Refusing non-isolated repository")

    def commit(message):
        git("add", "-A")
        git("commit", "-qm", message)
        return git("rev-parse", "HEAD")

    def scan(label, expected, source=None):
        guard()
        report = root / (label + ".json")
        command = [binary, "git", ".", "--log-opts=--all", "--config", str(RULE),
                   "--redact", "--no-banner", "--exit-code", "10",
                   "--report-format", "json", "--report-path", str(report)]
        rc = subprocess.run(command, cwd=repo, env=env).returncode
        require(rc == (10 if expected else 0), "Unexpected scanner exit code " + str(rc))
        hits = json.loads(report.read_text(encoding="utf-8")) or []
        require(len(hits) == expected, "Unexpected finding count")
        if expected:
            hit = hits[0]
            require((hit["File"], hit["RuleID"], hit["Commit"]) ==
                    ("demo.env", "week2-dummy", source), "Wrong file, rule or commit")
        print(f"{label} | commits={git('rev-list', '--count', '--all')} | "
              f"HEAD={git('rev-parse', '--short=12', 'HEAD')} | "
              f"demo.env in HEAD={bool(git('ls-files', '--', 'demo.env'))} | "
              f"findings={len(hits)} | exit={rc}")
        if expected:
            print("  week2-dummy | demo.env | commit=" + source[:12])

    git("init", "-q", "-b", "main")
    git("config", "user.name", "Offline drill")
    git("config", "user.email", "demo@example.invalid")
    guard()
    print("UTC", datetime.now(timezone.utc).isoformat(timespec="seconds"))
    print(git("--version"), "| git-filter-repo", version("git-filter-repo"))
    print("Gitleaks", subprocess.check_output([binary, "version"], text=True).strip(),
          "| week-02/lab.toml | git --all | remotes=0")
    note = repo / "notes.txt"
    note.write_text("Baseline\n", encoding="utf-8")
    commit("Start isolated demo")
    old = "LAB_ONLY_" + "A1" * 10
    (repo / "demo.env").write_text("DEMO=" + old + "\n", encoding="utf-8")
    note.write_text("Test mode\n", encoding="utf-8")
    source = commit("Add test configuration")
    scan("E7-before", 1, source)

    # Toy issuer and consumer in memory only. No real provider or network request.
    accepted = {old}
    consumer = old
    require(consumer in accepted, "Initial toy value rejected")
    accepted.remove(old)
    replacement = "replacement-demo"
    accepted.add(replacement)
    consumer = replacement
    require(old not in accepted and consumer in accepted, "Toy replacement failed")
    print("Mock issuer | old rejected | replacement accepted")
    git("rm", "-q", "demo.env")
    (repo / ".gitignore").write_text("demo.env\n", encoding="utf-8")
    commit("Stop tracking demo.env")
    require(not git("ls-files", "--", "demo.env"), "File still tracked")
    scan("E7-after-delete", 1, source)

    guard()
    before = git("rev-parse", "HEAD^{tree}")
    subprocess.run([sys.executable, "-m", "git_filter_repo", "--force",
                    "--path", "demo.env", "--invert-paths"],
                   cwd=repo, env=env, check=True, stdout=subprocess.PIPE)
    require(git("rev-parse", "HEAD^{tree}") == before, "Unexpected final tree change")
    require(not git("log", "--all", "--format=%H", "--", "demo.env"), "Historical path remains")
    require(git("rev-list", "--count", "--all") == "3", "Unexpected commit count")
    scan("E8-filtered", 0)
    print("PASS | current tree preserved | historical demo.env paths=0 | remotes=0")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gitleaks", default="gitleaks", help="Gitleaks executable")
    args = parser.parse_args()
    exe = shutil.which(args.gitleaks)
    require(exe and RULE.is_file(), "Check Gitleaks and week-02/lab.toml")
    with tempfile.TemporaryDirectory(prefix="w3-offline-") as directory:
        drill(Path(directory), str(Path(exe).resolve()))
