#!/usr/bin/env python3
"""Resolve immutable calendar versions for this release workflow."""
import argparse
import datetime as dt
import re
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def version_date(timestamp):
    stamp = dt.datetime.strptime(timestamp, "%Y-%m-%dT%H:%M:%SZ")
    return stamp.strftime("%Y.%m.%d")


def image_version(timestamp, run_number):
    if not re.fullmatch(r"[1-9][0-9]*", run_number):
        raise ValueError("Expected a positive workflow run number")
    day = version_date(timestamp)
    return f"{day}.{run_number}", f"{day.replace('.', '')}-{run_number}"


def release_version(timestamp, sha):
    day = version_date(timestamp)
    sha = git("rev-parse", "--verify", f"{sha}^{{commit}}")
    # Only recognize actual calendar tags; do not confuse traditional v0.x
    # tags with date versions. Retry across midnight must reuse a previous
    # calendar tag on the exact same commit.
    next_number = 1
    for tag in git("tag", "--list", "v*").splitlines():
        match = re.fullmatch(r"v(\d{4}\.\d{2}\.\d{2})(?:\.([2-9]|[1-9]\d+))?", tag)
        if not match:
            continue
        try:
            dt.datetime.strptime(match[1], "%Y.%m.%d")
        except ValueError:
            continue
        if git("rev-parse", "--verify", f"refs/tags/{tag}^{{commit}}") == sha:
            return tag
        if match[1] == day:
            next_number = max(next_number, int(match[2] or "1") + 1)
    return f"v{day}" + (f".{next_number}" if next_number > 1 else "")


def latest_for_commit(previous_tag, target_sha):
    previous = git("rev-parse", "--verify", f"refs/tags/{previous_tag}^{{commit}}")
    target = git("rev-parse", "--verify", f"{target_sha}^{{commit}}")
    result = subprocess.run(["git", "merge-base", "--is-ancestor", previous, target])
    if result.returncode not in (0, 1):
        result.check_returncode()
    return result.returncode == 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=("release", "image", "latest"))
    parser.add_argument("timestamp")
    parser.add_argument("ref_or_run")
    args = parser.parse_args()
    if args.kind == "release":
        print(release_version(args.timestamp, args.ref_or_run))
    elif args.kind == "latest":
        print(str(latest_for_commit(args.timestamp, args.ref_or_run)).lower())
    else:
        primary, legacy = image_version(args.timestamp, args.ref_or_run)
        print(f"version={primary}")
        print(f"legacy_version={legacy}")


if __name__ == "__main__":
    main()
