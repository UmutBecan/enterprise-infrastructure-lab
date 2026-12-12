#!/usr/bin/env python3
"""Backup capacity preflight: refuse to start a backup job that cannot finish.

The rule: free space must cover the last archive size times a safety factor,
plus a reserve that keeps the host usable. Standard library only.

    python tools/backup_preflight.py --path /var/backups --last-archive-gb 21.5
    exit 0 = enough space, 1 = not enough (do not start the job), 2 = bad input

Why a rule instead of a fixed free-space threshold: a fixed number ignores how
big the next archive will be. See docs/backup-capacity-incident.md.
"""
import argparse
import shutil
import sys

GIB = 1024 ** 3
DEFAULT_FACTOR = 1.3
DEFAULT_RESERVE_GIB = 2.0


def required_bytes(last_archive_bytes, factor=DEFAULT_FACTOR, reserve_bytes=DEFAULT_RESERVE_GIB * GIB):
    """Space the job needs: the last archive grown by `factor`, plus a reserve."""
    if last_archive_bytes < 0 or factor < 1 or reserve_bytes < 0:
        raise ValueError("last_archive_bytes and reserve_bytes must be >= 0 and factor >= 1")
    return int(last_archive_bytes * factor + reserve_bytes)


def check(free_bytes, last_archive_bytes, factor=DEFAULT_FACTOR, reserve_bytes=DEFAULT_RESERVE_GIB * GIB):
    """Return (ok, needed_bytes, missing_bytes). missing_bytes is 0 when ok."""
    needed = required_bytes(last_archive_bytes, factor, reserve_bytes)
    missing = max(0, needed - int(free_bytes))
    return missing == 0, needed, missing


def main(argv=None, out=print, free_fn=lambda p: shutil.disk_usage(p).free):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--path", required=True, help="directory the backup will be written to")
    ap.add_argument("--last-archive-gb", type=float, required=True, help="size of the most recent archive, in GiB")
    ap.add_argument("--factor", type=float, default=DEFAULT_FACTOR)
    ap.add_argument("--reserve-gb", type=float, default=DEFAULT_RESERVE_GIB)
    a = ap.parse_args(argv)
    try:
        free = free_fn(a.path)
        ok, needed, missing = check(free, int(a.last_archive_gb * GIB), a.factor, int(a.reserve_gb * GIB))
    except (OSError, ValueError) as e:
        out("ERROR: %s" % e)
        return 2
    out("free %.1f GiB, needed %.1f GiB (last archive %.1f x %.2f + reserve %.1f)"
        % (free / GIB, needed / GIB, a.last_archive_gb, a.factor, a.reserve_gb))
    if ok:
        out("RESULT: PASS, the job may start")
        return 0
    out("RESULT: FAIL, short by %.1f GiB; do not start the job, open an incident" % (missing / GIB))
    return 1


if __name__ == "__main__":
    sys.exit(main())
