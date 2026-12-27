"""Build the profile card from public GitHub repository metadata."""
from collections import Counter
from html import escape
import json
from pathlib import Path
import subprocess


def render(repos):
    owned = [r for r in repos if not r["private"] and not r["fork"]]
    if not owned:
        raise ValueError("No public repositories returned, preserving existing card")
    languages = Counter(r["language"] for r in owned if r["language"])
    top = sorted(languages.items(), key=lambda pair: (-pair[1], pair[0]))[:4]
    metrics = [
        ("Repositories", len(owned)),
        ("Stars", sum(r["stargazers_count"] for r in owned)),
        ("Forks", sum(r["forks_count"] for r in owned)),
    ]
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="290" viewBox="0 0 900 290">',
        '<title>Public repositories excluding forks</title>',
        '<style>@media(prefers-color-scheme:light){rect:first-of-type[rx="18"],rect[rx="20"]{fill:#e9f3ff}'
        'text{fill:#102f52}rect[fill="#61e6de"],rect[fill="#60e3d9"]{fill:#118886}'
        'rect[fill="#294362"]{fill:#cbdff7}}</style>',
        '<rect width="900" height="290" rx="18" fill="#0b1b32"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif" fill="#f2f7ff">',
    ]
    for i, (label, value) in enumerate(metrics):
        x = 38 + 292 * i
        parts.append(f'<text x="{x}" y="65" font-size="44" font-weight="bold">{value}</text>')
        parts.append(f'<text x="{x}" y="99" font-size="23" fill="#bcd6fa">{label}</text>')
    parts.append('<path d="M38 124H862" stroke="#32517b"/>')
    for i, (language, count) in enumerate(top):
        x, y = 38 + 435 * (i % 2), 168 + 69 * (i // 2)
        parts.extend([
            f'<text x="{x}" y="{y}" font-size="23">{escape(language)}</text>',
            f'<text x="{x+385}" y="{y}" text-anchor="end" font-size="23">{count}</text>',
            f'<rect x="{x}" y="{y+13}" width="385" height="7" rx="3" fill="#294362"/>',
            f'<rect x="{x}" y="{y+13}" width="{385*count/len(owned):.2f}" height="7" rx="3" fill="#61e6de"/>',
        ])
    return "\n".join(parts + ["</g></svg>", ""])


if __name__ == "__main__":
    pages = subprocess.check_output([
        "gh", "api", "--paginate", "--slurp",
        "users/akramlatif/repos?type=owner&per_page=100",
    ])
    from activity import publish
    from gallery import update

    repos = [repo for page in json.loads(pages) for repo in page]
    card = render(repos)
    readme = Path("README.md")
    updated = update(readme.read_text(encoding="utf-8"), repos)
    publish(repos)
    readme.write_bytes(updated.encode())
    Path("assets/stats.svg").write_bytes(card.encode())
