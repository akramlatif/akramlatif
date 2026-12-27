"""Check public profile links. LinkedIn blocks anonymous automated checks."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os
import re
import subprocess
from urllib.parse import urlsplit


def check(url):
    if not url.startswith("https://"):
        return url.startswith("mailto:") or Path(url).is_file()
    if urlsplit(url).hostname == "www.linkedin.com":
        print("Manual check required:", url)
        return True
    result = subprocess.run([
        "curl", "--silent", "--show-error", "--location", "--fail",
        "--max-time", "20", "--retry", "2", "--output", os.devnull,
        "--proto", "=https", "--", url,
    ])
    return result.returncode == 0


if __name__ == "__main__":
    source = Path("README.md").read_text(encoding="utf-8")
    links = sorted(set(re.findall(r'\]\(([^)]+)\)|(?:src(?:set)?|href)="([^"]+)"', source)))
    urls = [a or b for a, b in links]
    with ThreadPoolExecutor(max_workers=3) as pool:
        failures = [url for url, ok in zip(urls, pool.map(check, urls)) if not ok]
    if failures:
        raise SystemExit("Unavailable links: " + ", ".join(failures))
    print("Profile links and local files checked.")
