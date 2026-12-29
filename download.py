"""Download or verify a selection of the Global Job Postings release. Python 3.9+."""
import argparse
import csv
import hashlib
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile
from time import sleep
from zipfile import BadZipFile, ZipFile

REPOSITORY = "xiaoyangyyy/global-job-postings"
TAG = "v2026.12.29"
ROOT = Path(__file__).resolve().parent
GROUPS = {
    "all": {"metadata", "postings-ats", "postings-other", "ats-daily", "archive-links"},
    "postings": {"postings-ats", "postings-other"},
    "ats": {"postings-ats"},
    "other": {"postings-other"},
    "daily": {"ats-daily"},
    "links": {"archive-links"},
    "metadata": {"metadata"},
}


def read_csv(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(2**20), b""):
            h.update(block)
    return h.hexdigest()


def destination(folder, name):
    parts = PurePosixPath(name).parts
    if (not parts or parts[0] not in {"metadata", "postings", "ats_daily", "archive_links"}
            or not re.fullmatch(r"[a-zA-Z0-9_./-]+", name)
            or any(part in {"", ".", ".."} for part in name.split("/"))):
        raise ValueError(f"Unexpected file name {name!r}")
    target = folder.joinpath(*parts)
    if target.resolve() != target:
        raise ValueError(f"Refusing to write through a link at {target}")
    return target


def check(path, record):
    if path.stat().st_size != int(record["bytes"] if "bytes" in record else record["size"]):
        raise ValueError(f"Size differs from manifest for {path}")
    if digest(path) != record["sha256"]:
        raise ValueError(f"SHA-256 mismatch for {path}")


def download(package, archive):
    if not shutil.which("gh"):
        raise RuntimeError("Install GitHub CLI and sign in with an account that can read this repository.")
    for attempt in range(3):
        candidate = archive.with_suffix(f".attempt{attempt}")
        cmd = ["gh", "release", "download", TAG, "--repo", REPOSITORY,
               "--pattern", package["asset"], "--output", str(candidate)]
        try:
            subprocess.run(cmd, check=True)
            check(candidate, package)
            candidate.replace(archive)
            return
        except (subprocess.CalledProcessError, ValueError):
            if attempt == 2:
                raise
            sleep(2 ** (attempt + 1))


def extract(package, files, out, missing, temp):
    archive = temp / "download.zip"
    download(package, archive)
    with ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(files):
            raise ValueError(f"Unexpected contents in {package['asset']}")
        for name, dest in missing:
            if z.getinfo(name).file_size != int(files[name]["size"]):
                raise ValueError(f"Unexpected uncompressed length for {name}")
            staged = temp / "file"
            with z.open(name) as src, staged.open("xb") as f:
                shutil.copyfileobj(src, f, 2**20)
            check(staged, files[name])
            dest.parent.mkdir(exist_ok=True, parents=True)
            if dest.exists() or destination(out, name) != dest:
                raise FileExistsError(f"Output path already exists or changed: {dest}")
            os.replace(staged, dest)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("selection", choices=GROUPS, nargs="?", default="all")
    parser.add_argument("--source", help="Single source, for example greenhouse or workday")
    parser.add_argument("--out", type=Path, default=ROOT, help="Destination folder (default: repository root)")
    parser.add_argument("--verify-only", action="store_true", help="Check local files without using the network")
    parser.add_argument("--list", action="store_true", help="Print the selected packages without downloading")
    args = parser.parse_args()
    selected = [p for p in read_csv("packages.csv") if p["group"] in GROUPS[args.selection]
                and (not args.source or p["source"] == args.source.lower())]
    if not selected:
        parser.error("No packages matched. See packages.csv for available sources.")
    members = {p["asset"]: {} for p in selected}
    for row in read_csv("members.csv"):
        if row["asset"] in members:
            members[row["asset"]][row["path"]] = row
    total = sum(int(p["bytes"]) for p in selected)
    n_files = sum(int(p["members"]) for p in selected)
    print(f"{len(selected)} ZIP packages, {n_files} files, {total/1e9:.3f} GB", flush=True)
    if args.list:
        for p in selected:
            print(p["asset"], p["bytes"], p["rows"])
        return
    out = args.out.expanduser().resolve()
    if not args.verify_only:
        out.mkdir(exist_ok=True, parents=True)
    for i, p in enumerate(selected, 1):
        files = members[p["asset"]]
        if not re.fullmatch(r"[a-z0-9-]+\.zip", p["asset"]) or len(files) != int(p["members"]):
            raise ValueError("Invalid package manifest")
        missing = []
        for name, record in files.items():
            path = destination(out, name)
            if path.exists():
                check(path, record)
            else:
                missing.append((name, path))
        label = f"[{i}/{len(selected)}] {p['asset']}"
        if not missing:
            print(label, "verified", flush=True)
            continue
        if args.verify_only:
            raise FileNotFoundError(f"Missing {missing[0][1]}")
        print(label, "downloading", flush=True)
        with tempfile.TemporaryDirectory(dir=out, prefix=".download-") as folder:
            extract(p, files, out, missing, Path(folder))
        print(label, "verified", flush=True)
    print(f"OK: {n_files} verified files in {out}")


if __name__ == "__main__":
    try:
        run()
    except (OSError, ValueError, RuntimeError, BadZipFile, subprocess.CalledProcessError) as exc:
        print(f"Stopped: {exc}", file=sys.stderr)
        sys.exit(1)
