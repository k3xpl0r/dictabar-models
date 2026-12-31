"""Check anonymous full and resumed downloads for each published catalog."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile

repo = os.environ["GITHUB_REPOSITORY"]
for manifest in sorted(Path(".").glob("*-models-v*.json")):
    assets = json.loads(manifest.read_text())
    first = next(iter(assets))
    largest = max(assets, key=lambda n: assets[n]["bytes"])
    smallest = min(assets, key=lambda n: assets[n]["bytes"])
    for name in dict.fromkeys([first, smallest, largest]):
        spec = assets[name]
        url = f"https://github.com/{repo}/releases/download/{manifest.stem}/{name}"
        length = spec["bytes"]
        start = max(0, length - 1024)
        curl = ["curl", "-fsSL", "--retry", "4", "--retry-all-errors", "--max-time", "90",
                "-H", "Accept-Encoding: identity"]
        with tempfile.TemporaryDirectory() as tmp:
            headers = Path(tmp, "headers")
            tail = subprocess.check_output([*curl, "-D", str(headers), "-r", f"{start}-", url])
            expected = f"content-range: bytes {start}-{length - 1}/{length}"
            if expected not in headers.read_text().lower().splitlines() or len(tail) != length - start:
                raise ValueError(f"Invalid resume response for {name}")
        if length < 5_000_000:
            full = subprocess.check_output([*curl, url])
            if not full.endswith(tail) or hashlib.sha256(full).hexdigest() != spec["sha256"]:
                raise ValueError(f"Invalid file for {name}")
        print("Verified public download", name)
