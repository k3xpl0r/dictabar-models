"""Verify release assets against the catalog. Only incomplete drafts may change."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

tag = sys.argv[1]
repo = os.environ["GITHUB_REPOSITORY"]
files = json.loads(Path(tag + ".json").read_text())
expected = {n: (s["bytes"], "sha256:" + s["sha256"]) for n, s in files.items()}


def gh(*args):
    return subprocess.check_output(["gh", *args], text=True)


def inspect_release():
    release = json.loads(gh("release", "view", tag, "--json", "assets,isDraft"))
    assets = {a["name"]: (a["size"], a["digest"]) for a in release["assets"]}
    return release["isDraft"], assets


def fetch(name):
    spec = files[name]
    path = Path(tmp, name)
    with path.open("wb") as out:
        for url in spec["urls"]:
            subprocess.run(["curl", "-fsSL", "--retry", "4", "--max-time", "300", url],
                           stdout=out, check=True)
    with path.open("rb") as src:
        if path.stat().st_size != spec["bytes"] or hashlib.file_digest(src, "sha256").hexdigest() != spec["sha256"]:
            raise ValueError(name)
    print("Verified", name, flush=True)


existing = json.loads(gh("release", "list", "--limit", "100", "--json", "tagName"))
creating = not any(r["tagName"] == tag for r in existing)
actual = {}
if not creating:
    draft, actual = inspect_release()
    if not draft:
        if actual != expected:
            raise ValueError(f"Published assets differ from {tag}.json. Use a new version.")
        sys.exit(0)
    if actual.keys() - expected.keys():
        raise ValueError("Unexpected files in draft")

missing = [n for n in files if actual.get(n) != expected[n]]
with tempfile.TemporaryDirectory() as tmp:
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, missing))
    if creating:
        gh("release", "create", tag, "--draft", "--target", os.environ["GITHUB_SHA"], "--title", tag,
           "--notes", f"On-device models for Dictabar. [Checksums and sources](https://github.com/{repo}/blob/{tag}/{tag}.json) · [Credits and licenses](https://github.com/{repo}/tree/{tag})")
    for start in range(0, len(missing), 25):
        batch = missing[start:start + 25]
        print(f"Uploading {start + 1}–{start + len(batch)} of {len(missing)}", flush=True)
        gh("release", "upload", tag, "--clobber", *(str(Path(tmp, n)) for n in batch))
    draft, actual = inspect_release()
    if not draft or actual != expected:
        raise ValueError("Release metadata mismatch")
    gh("release", "edit", tag, "--draft=false")
