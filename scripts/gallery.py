"""Update the public project gallery between explicit Markdown markers."""
from datetime import date
from html import escape
from urllib.parse import quote

PROJECTS = [
    ("ProofLearnAI", "ProofLearn", "prooflearn", "Personalized viva questions based on student submissions."),
    ("AI_Network_Guardian", "Network Guardian", "guardian", "Investigate rate alerts in one-second traffic samples."),
    ("NOVA", "NOVA", "nova", "A local Windows assistant with permission checks."),
    ("AI-Driven-WiFi-Security-Analyzer", "WiFi Analyzer", "wifi", "Review WiFi security findings in a local dashboard."),
    ("ai-smart-study-system", "SmartStudy AI", "study", "Turn notes and PDFs into quizzes and explanations."),
    ("AI-Driven-BTIS-Design", "Behavioral Threat Intelligence", "btis", "Explore unusual behavior in activity data."),
]


def link(repo, title):
    return f'[{title}](https://github.com/akramlatif/{quote(repo["name"])})'


def card(repo, title, image, description):
    stamp = date.fromisoformat(repo["pushed_at"][:10]).strftime("%b %Y")
    forks = str(repo["forks_count"]) + (" fork" if repo["forks_count"] == 1 else " forks")
    status = "Archived" if repo["archived"] else f"Updated {stamp}"
    url = 'https://github.com/akramlatif/' + quote(repo["name"])
    preview = f'<img src="assets/previews/{image}.png" width="100%" alt="{escape(title)} preview">'
    if image == "nova":
        preview = ('<picture><source media="(prefers-reduced-motion: no-preference)" '
                   f'srcset="assets/previews/nova.gif">{preview}</picture>')
    return (f'<a href="{url}">{preview}<br><strong>{escape(title)}</strong></a><br><br>'
            f'{escape(description)}<br><br>'
            f'<code>{escape(repo["language"] or "Code")}</code> &middot; {repo["stargazers_count"]} &#9733; &middot; '
            f'{forks}<br>{status}')


def update(source, repos):
    owned = {r["name"]: r for r in repos if not r["private"] and not r["fork"]}
    cards = [card(owned[name], *args) if name in owned else "Project unavailable"
             for name, *args in PROJECTS]
    rows = ['<table>', '<tr><th width="50%">AI &amp; education</th><th width="50%">Security</th></tr>']
    for left, right in zip(cards[::2], cards[1::2]):
        rows.extend(['<tr>', f'<td width="50%" valign="top">{left}</td>',
                     f'<td width="50%" valign="top">{right}</td>', '</tr>'])
    rows.append('</table>')
    top = sorted(owned.values(), key=lambda r: (-r["stargazers_count"], r["name"]))[:3]
    leaders = [link(r, r["name"]) + f' ({r["stargazers_count"]} stars)' for r in top]
    rows.extend(["", "**Most starred** · " + " · ".join(leaders)])
    start, end = "<!-- gallery -->", "<!-- /gallery -->"
    if source.count(start) != 1 or source.count(end) != 1 or source.index(start) > source.index(end):
        raise ValueError("Expected one gallery region")
    return source.split(start)[0] + start + "\n" + "\n".join(rows) + "\n" + end + source.split(end)[1]
