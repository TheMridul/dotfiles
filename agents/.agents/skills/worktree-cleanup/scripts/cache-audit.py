#!/usr/bin/env python3
"""Read-only audit of package, build and container caches. Deletes nothing.

Prints one tab-separated row per cache over the size limit, with the tool's own
cleanup command. See ../SKILL.md for what each kind means and how to act on it.

Usage: cache-audit.py [--min MIB]
"""
import argparse
import concurrent.futures
import json
import os
import re
import shutil
import subprocess
import time

HOME = os.path.expanduser("~")


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=20).stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def home(*parts):
    return os.path.join(HOME, *parts)


def cache_home(*parts):
    return os.path.join(os.environ.get("XDG_CACHE_HOME") or home(".cache"), *parts)


def data_home(*parts):
    return os.path.join(os.environ.get("XDG_DATA_HOME") or home(".local/share"), *parts)


def npm_caches():
    """Every npm cache near home, since apps keep private ones."""
    found = []
    for root, dirs, _ in os.walk(HOME):
        depth = os.path.relpath(root, HOME).count(os.sep) + (root != HOME)
        if "_cacache" in dirs or "_npx" in dirs:
            found.append(root)
            dirs[:] = []
        elif depth >= 3:
            dirs[:] = []
        else:
            dirs[:] = [d for d in dirs if d not in ("node_modules", ".git", "worktrees")]
    return found


def known():
    """Yield (name, path, kind, command, process names that use it)."""
    go = {"go", "gopls", "compile", "link", "golangci-lint", "staticcheck", "dlv"}
    yield "go build", run("go", "env", "GOCACHE") or cache_home("go-build"), "clear", "go clean -cache (run go-cache-audit.py first)", go
    yield "go modules", run("go", "env", "GOMODCACHE") or home("go/pkg/mod"), "clear", "go clean -modcache", go
    yield "uv", os.environ.get("UV_CACHE_DIR") or cache_home("uv"), "prune", "uv cache prune", {"uv", "uvx"}
    # The store sits in a different place on macOS, with PNPM_HOME, or by config.
    for store in {data_home("pnpm/store"), home("Library/pnpm/store"), os.path.join(os.environ.get("PNPM_HOME") or data_home("pnpm"), "store")}:
        yield "pnpm store", store, "prune", "pnpm store prune", {"pnpm", "pnpm.cjs", "pnpm.mjs"}
    npm = {"npm", "npx", "npm-cli.js", "npx-cli.js"}
    for root in npm_caches():
        where = "" if root == home(".npm") else f" --cache {root}"
        yield "npm downloads", os.path.join(root, "_cacache"), "clear", f"npm cache clean --force{where}", npm
        yield "npx installs", os.path.join(root, "_npx"), "clear", f"npm cache npx rm --force{where}", npm
    yield "yarn", cache_home("yarn"), "clear", "yarn cache clean", {"yarn", "yarn.js"}
    yield "yarn berry", home(".yarn/berry/cache"), "clear", "yarn cache clean --all", {"yarn", "yarn.js"}
    yield "bun", home(".bun/install/cache"), "clear", "bun pm cache rm", {"bun", "bunx"}
    yield "pip", cache_home("pip"), "clear", "pip cache purge", {"pip", "pip3"}
    yield "cargo downloads", home(".cargo/registry"), "expires", "-", {"cargo"}
    yield "gradle", home(".gradle/caches"), "expires", "-", {"GradleDaemon"}
    yield "homebrew", home("Library/Caches/Homebrew") if os.path.isdir(home("Library")) else cache_home("Homebrew"), "prune", "brew cleanup", {"brew"}
    yield "playwright browsers", cache_home("ms-playwright"), "clear", "npx playwright uninstall --all", {"playwright"}
    yield "podman", data_home("containers/storage"), "prune", "podman image prune", {"podman", "conmon", "buildah"}


def size_of(path):
    """Return (bytes, whether some folders could not be read and so are missing)."""
    done = subprocess.run(["du", "-skx", path], capture_output=True, text=True)
    return (int(done.stdout.split()[0]) * 1024 if done.stdout else 0), "ermission denied" in done.stderr


def processes():
    """Return each process as (names, command words)."""
    rows = []
    for pid in filter(str.isdigit, os.listdir("/proc") if os.path.isdir("/proc") else []):
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as f:
                words = [os.fsdecode(w) for w in f.read().split(b"\0") if w]
        except OSError:
            continue
        if int(pid) == os.getpid() or not words:
            continue
        # npm renames itself to one string such as "npm install".
        first = words[0].split(" ")[0] if len(words) == 1 else words[0]
        names = {os.path.basename(first)}
        if re.match(r"(node|python[\d.]*|bun)$", os.path.basename(first)) and len(words) > 1:
            names.add(os.path.basename(words[1]))
        if os.path.basename(first) == "java":
            names |= {w.rsplit(".", 1)[-1] for w in words[1:]}
        rows.append((names, words))
    return rows


def open_files():
    """Return every path that a process of ours holds open, maps or works in."""
    held = set()
    for pid in filter(str.isdigit, os.listdir("/proc") if os.path.isdir("/proc") else []):
        base = f"/proc/{pid}"
        try:
            links = [f"{base}/cwd", f"{base}/exe"] + [f"{base}/fd/{n}" for n in os.listdir(f"{base}/fd")]
            with open(f"{base}/maps") as f:
                held.update(line.split(None, 5)[5].rstrip("\n") for line in f if " /" in line)
        except OSError:
            continue
        for link in links:
            try:
                held.add(os.readlink(link))
            except OSError:
                pass
    return held


def in_use(path, names, table, held):
    """The tool that owns the cache is running, or something has a file open in it."""
    return any(names & seen or any(w.startswith(path + "/") for w in words[:2]) for seen, words in table) or any(
        h == path or h.startswith(path + "/") for h in held
    )


def newest(path):
    """Return the days since any file in the cache last changed."""
    latest = 0
    for root, _, files in os.walk(path):
        for name in files:
            try:
                latest = max(latest, os.lstat(os.path.join(root, name)).st_mtime)
            except OSError:
                pass
    return (time.time() - latest) / 86400 if latest else None


def podman_note(path):
    """Read podman's records directly, since an agent sandbox may block podman."""
    try:
        with open(os.path.join(path, "overlay-images/images.json")) as f:
            images = json.load(f)
        with open(os.path.join(path, "overlay-containers/containers.json")) as f:
            boxes = json.load(f)
        volumes = len([v for v in os.scandir(os.path.join(path, "volumes")) if v.is_dir()])
    except (OSError, ValueError):
        return ""
    loose = sum(not i.get("names") for i in images)
    return f"{loose} of {len(images)} images untagged; {len(boxes)} containers, {volumes} volumes (keep)"


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--min", type=int, default=200, metavar="MIB", help="hide smaller caches (default 200)")
    limit = args.parse_args().min * 2**20

    rows, paths = [], set()
    for name, path, kind, command, names in known():
        real = os.path.realpath(path)
        if os.path.isdir(real) and real not in paths:
            paths.add(real)
            rows.append((name, real, kind, command, names))
    top = cache_home()
    for entry in os.scandir(top) if os.path.isdir(top) else []:
        real = os.path.realpath(entry.path)
        if entry.is_dir(follow_symlinks=False) and not any(p == real or p.startswith(real + "/") for p in paths):
            rows.append((entry.name, real, "unknown", "-", set()))

    table, held = processes(), open_files()
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        sizes = list(pool.map(lambda r: size_of(r[1]), rows))
    print("SIZE\tKIND\tIN_USE\tCACHE\tPATH\tCLEANUP\tNOTE")
    for (size, partial), (name, path, kind, command, names) in sorted(zip(sizes, rows), key=lambda r: -r[0][0]):
        if size < limit:
            continue
        note = podman_note(path) if name == "podman" else ""
        if kind == "unknown":
            days = newest(path)
            note = "" if days is None else f"last write {days:.0f}d ago"
        if partial:
            note = "; ".join(filter(None, [note, "real size is higher, some folders are unreadable"]))
        used = "yes" if in_use(path, names, table, held) else "no" if table else "?"
        print(f"{size / 2**30:.1f}G\t{kind}\t{used}\t{name}\t{path.replace(HOME, '~', 1)}\t{command}\t{note}")
    if shutil.which("docker"):
        print("\n" + (run("docker", "system", "df") or "docker: not running, so not measured"))


if __name__ == "__main__":
    main()
