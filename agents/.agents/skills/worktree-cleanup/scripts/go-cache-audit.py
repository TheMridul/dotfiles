#!/usr/bin/env python3
"""Read-only audit of the Go build cache. Deletes nothing.

Go keys each compiled package on its checkout path unless -trimpath is set, so
every worktree fills the cache with its own copies. This prints the cache size,
an estimate of what clearing it frees, what Go will expire by itself, and which
checkouts the large entries came from. See ../SKILL.md for how to act on it.

Usage: go-cache-audit.py [--top N]
"""
import argparse
import collections
import datetime
import multiprocessing
import os
import random
import re
import subprocess
import tempfile
import time

GIB = 2**30
BLOCK = 128 * 1024  # btrfs compresses in 128 KiB pieces
SCAN_MIN = 2**20  # entries under 1 MiB are counted but not traced
HEAD = 3_000_000  # the paths sit near the start of an archive
# From cmd/go/internal/cache: unused for 5 days plus an hour, checked daily.
EXPIRE = 5 * 86400 + 3600
TRIM_EVERY = 86400
BUSY = {"go", "gopls", "compile", "link", "asm", "cgo", "vet", "golangci-lint", "staticcheck", "govulncheck", "dlv"}


def run(*cmd):
    try:
        return subprocess.run(cmd, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def go_env(name):
    return run("go", "env", name)


def path_pattern(skip):
    """Match a source directory under home or a temp folder.

    Archives store strings back to back with no separator, so a match may not
    run through one file name into the next path.
    """
    bases = {os.path.expanduser("~"), "/tmp", "/var/tmp", tempfile.gettempdir()}
    starts = b"|".join(re.escape(os.fsencode(b)) for b in sorted(bases, key=len, reverse=True))
    never = b"|".join(re.escape(os.fsencode(s.rstrip("/") + "/")) for s in skip if s)
    return re.compile(
        rb"(?!" + never + rb")((?:" + starts + rb")(?:/(?!home/|tmp/)(?:(?!\.go)[\w.@+-]){1,100}){1,20}?)/[\w.-]{1,80}?\.go"
    )


def source_dir(job):
    path, size = job
    try:
        with open(path, "rb") as f:
            data = f.read(HEAD)
    except OSError:
        return size, None  # expired while we were reading
    if not data.startswith(b"!<arch>"):
        return size, None
    seen = collections.Counter()
    for i, m in enumerate(PATTERN.finditer(data)):
        seen[m[1]] += 1
        if i >= 400:
            break
    return size, os.fsdecode(seen.most_common(1)[0][0]) if seen else None


def init(pattern):
    global PATTERN
    PATTERN = pattern


def checkout(directory):
    """Return (root, exists). A missing checkout is named by its first missing part."""
    at, missing = directory, None
    while not os.path.isdir(at):
        missing, at = at, os.path.dirname(at)
    alive = at
    while at != "/":
        if os.path.exists(os.path.join(at, ".git")):
            return at, True
        at = os.path.dirname(at)
    return (missing, False) if missing else (alive, True)


def compressed_share(cache, files):
    """Estimate the share of the shown size that btrfs really stores, or None."""
    if "compress" not in run("findmnt", "-no", "OPTIONS", "-T", cache):
        return None
    raw = stored = 0
    rng = random.Random(1)
    for path, size, _ in rng.choices(files, weights=[f[1] for f in files], k=300):
        try:
            with open(path, "rb") as f:
                f.seek(rng.randrange(0, max(1, -(-size // BLOCK))) * BLOCK)
                block = f.read(BLOCK)
        except OSError:
            continue
        if not block:
            continue
        try:
            packed = len(subprocess.run(["zstd", "-1", "-c"], input=block, capture_output=True, check=True).stdout)
        except (OSError, subprocess.CalledProcessError):
            return None
        pages = -(-len(block) // 4096) * 4096
        raw += pages
        stored += min(pages, -(-packed // 4096) * 4096)
    return stored / raw if raw else None


def busy(cache_dirs):
    """Go tools running now, and test binaries running from a temp build folder."""
    found = []
    for pid in filter(str.isdigit, os.listdir("/proc")):
        try:
            exe = os.readlink(f"/proc/{pid}/exe")
        except OSError:
            continue
        if os.path.basename(exe) in BUSY or any(exe.startswith(d + "/") for d in cache_dirs):
            found.append(f"{pid} {exe}")
    return found


def leftovers():
    """go-build* work folders that a killed build never removed."""
    places = {go_env("GOTMPDIR"), tempfile.gettempdir(), "/tmp", os.path.expanduser("~/.cache/go-tmp")}
    rows = []
    for place in sorted(p for p in places if p and os.path.isdir(p)):
        for entry in os.scandir(place):
            if re.fullmatch(r"go-build\d+", entry.name) and entry.is_dir(follow_symlinks=False):
                size = int((run("du", "-s", "-B1", entry.path) or "0").split()[0])
                rows.append((entry.path, size, (time.time() - entry.stat().st_mtime) / 86400))
    return rows


def main():
    args = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    args.add_argument("--top", type=int, default=10, help="checkouts to list (default 10)")
    top = args.parse_args().top

    cache = go_env("GOCACHE")
    if not cache or not os.path.isdir(cache):
        raise SystemExit("no Go build cache found")

    files = []
    for root, _, names in os.walk(cache):
        # Go expires only the two-letter hash folders, not the fuzz corpus.
        if not re.fullmatch(r"[0-9a-f]{2}", os.path.relpath(root, cache)):
            continue
        for name in names:
            try:
                st = os.stat(os.path.join(root, name))
            except OSError:
                continue
            files.append((os.path.join(root, name), st.st_blocks * 512, st.st_mtime))
    total = sum(f[1] for f in files)
    now = time.time()
    expired = sum(size for _, size, used in files if now - used > EXPIRE)

    print(f"cache\t{cache}")
    print(f"shown size\t{total / GIB:.1f} GiB in {len(files)} files")
    share = compressed_share(cache, files) if total else None
    if share is None:
        print("clearing frees\tthe shown size (no compression measured)")
    else:
        print(f"clearing frees\tabout {total * share / GIB:.0f} GiB (compressed to {share:.0%}, from a sample)")
    try:
        with open(os.path.join(cache, "trim.txt")) as f:
            due = int(f.read()) + TRIM_EVERY
        when = "on the next go command" if due <= now else f"after {datetime.datetime.fromtimestamp(due):%d %b %H:%M}"
    except (OSError, ValueError):
        when = "on the next go command"
    print(f"expires by itself\t{expired / GIB:.1f} GiB, {when}")
    flags = go_env("GOFLAGS")
    print(f"trimpath\t{'on' if '-trimpath' in flags.split() else 'OFF'} (GOFLAGS={flags!r})")

    tmp = leftovers()
    running = busy([t[0] for t in tmp])
    print(f"running now\t{'; '.join(running) or 'none'}")

    sizes, copies, unknown = collections.Counter(), collections.Counter(), 0
    seen = {}
    jobs = [(path, size) for path, size, _ in files if size >= SCAN_MIN]
    pattern = path_pattern([go_env("GOMODCACHE"), go_env("GOROOT"), cache])
    with multiprocessing.Pool(min(6, os.cpu_count() or 1), init, (pattern,)) as pool:
        for size, directory in pool.imap_unordered(source_dir, jobs, 32):
            if directory is None:
                unknown += size
                continue
            if directory not in seen:
                seen[directory] = checkout(directory)
            sizes[seen[directory]] += size
            copies[seen[directory]] += 1
    gone = [k for k in sizes if not k[1]]
    print(f"from checkouts\t{sum(sizes.values()) / GIB:.1f} GiB across {len(sizes)}")
    print(f"from deleted ones\t{sum(sizes[k] for k in gone) / GIB:.1f} GiB across {len(gone)}")
    print(f"no checkout found\t{unknown / GIB:.1f} GiB (dependencies, standard library, trimpath builds)")

    print("\nSIZE\tENTRIES\tSTATE\tCHECKOUT")
    for key, size in sizes.most_common(top):
        print(f"{size / GIB:.2f}G\t{copies[key]}\t{'exists' if key[1] else 'deleted'}\t{key[0]}")
    if tmp:
        print("\nSIZE\tAGE\tLEFTOVER BUILD FOLDER")
        for path, size, age in sorted(tmp, key=lambda t: -t[1]):
            print(f"{size / GIB:.2f}G\t{age:.0f}d\t{path}")


if __name__ == "__main__":
    main()
