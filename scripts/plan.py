"""Plan builds/deployments for GitHub Actions without skipping branch unit tests."""
import json
import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

APP_PATHS = ("app/", "tests/", "scripts/", ".github/")
APP_FILES = {"pyproject.toml", "Dockerfile", "docker-compose.yml", ".dockerignore"}
DOC_PATHS = ("docs/", ".github/workflows/")
SEMVER = re.compile(r"v\d+\.\d+\.\d+")


def changed_paths(base: str, head: str, merge_base: bool = False) -> list[str] | None:
    """Return None if history is unavailable, making the pipeline build conservatively."""
    if not base or not head or set(base) == {"0"}:
        return None
    diff = "..." if merge_base else ".."
    # Both hashes come from GitHub event payload, not shell interpolation.
    result = subprocess.run(
        ["git", "diff", "--name-only", "-z", f"{base}{diff}{head}", "--"],
        capture_output=True,
        check=False,
        text=True,
    )
    if result.returncode:
        return None
    return [p for p in result.stdout.split("\0") if p]


@dataclass(frozen=True)
class Plan:
    build: bool
    docs: bool
    stub: bool
    trusted: bool
    release: bool
    tests: bool
    pages: bool


def select(
    event: str,
    ref: str,
    source_branch: str,
    paths: list[str] | None,
    force_build: bool = False,
    force_docs: bool = False,
    mode: str = "auto",
    stubs_enabled: bool = True,
    tag_on_master: bool = True,
) -> Plan:
    master = ref == "refs/heads/master"
    branch = ref.removeprefix("refs/heads/") if ref.startswith("refs/heads/") else ""
    tag = ref.removeprefix("refs/tags/") if ref.startswith("refs/tags/") else ""
    is_release = bool(SEMVER.fullmatch(tag)) and tag_on_master and event == "push"
    tests = source_branch != "master" if event == "pull_request" else not master
    if event == "schedule":
        return Plan(False, False, False, False, False, tests, False)
    if event == "workflow_dispatch":
        build = force_build or mode == "stub"
        docs = force_docs
    elif tag:
        build, docs = is_release, False
    else:
        build = paths is None or any(
            p in APP_FILES or p.startswith(APP_PATHS) for p in paths
        )
        docs = paths is None or any(p.startswith(DOC_PATHS) for p in paths)
    trusted = build and event != "pull_request" and (master or is_release)
    stub = (
        build and stubs_enabled and event != "pull_request" and mode != "none"
        and (mode == "stub" or master or branch.startswith("deploy/") or is_release)
    )
    pages = docs and master and event != "pull_request"
    return Plan(build, docs, stub, trusted, is_release, tests, pages)


def main() -> None:
    event = os.environ["GITHUB_EVENT_NAME"]
    ref = os.environ["GITHUB_REF"]
    data = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
    src = data.get("pull_request", {}).get("head", {}).get("ref", "")
    paths = None
    if event == "pull_request":
        pr = data["pull_request"]
        paths = changed_paths(pr["base"]["sha"], pr["head"]["sha"], merge_base=True)
    elif event == "push" and ref.startswith("refs/heads/"):
        paths = changed_paths(data.get("before", ""), os.environ["GITHUB_SHA"])
    tag_on_master = True
    if ref.startswith("refs/tags/") and SEMVER.fullmatch(ref.removeprefix("refs/tags/")):
        tag_on_master = subprocess.run(
            ["git", "merge-base", "--is-ancestor", "HEAD", "refs/remotes/origin/master"],
            check=False,
        ).returncode == 0
        if not tag_on_master:
            raise SystemExit("Release tags must point to a commit on master.")
    plan = select(
        event, ref, src, paths,
        force_build=os.environ.get("FORCE_BUILD") == "true",
        force_docs=os.environ.get("FORCE_DOCS") == "true",
        mode=os.environ.get("DEPLOY_MODE") or "auto",
        stubs_enabled=os.environ.get("ENABLE_DEPLOY_STUB", "true").lower() == "true",
        tag_on_master=tag_on_master,
    )
    print("Changed files:", paths if paths is not None else "unknown/all")
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        for key, value in vars(plan).items():
            print(f"{key}={str(value).lower()}", file=output)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as summary:
        print("## Pipeline plan\n\n| Job | Enabled |\n|---|---|", file=summary)
        for key, value in vars(plan).items():
            print(f"| {key} | {str(value).lower()} |", file=summary)


if __name__ == "__main__":
    main()
