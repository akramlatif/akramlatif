"""Update the public project gallery between explicit Markdown markers."""
from datetime import date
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
    return (f'**{link(repo, title)}**<br><br>'
            f'{link(repo, f"![{title} preview](assets/{image}.png)")}<br><br>'
            f'{description}<br><br>'
            f'`{repo["language"] or "Code"}` · {repo["stargazers_count"]} ★ · '
            f'{forks}<br>{status}')


def update(source, repos):
    owned = {r["name"]: r for r in repos if not r["private"] and not r["fork"]}
    cards = [card(owned[name], *args) if name in owned else "Project unavailable"
             for name, *args in PROJECTS]
    rows = ["| AI & education | Security |", "| --- | --- |"]
    rows.extend(f"| {a} | {b} |" for a, b in zip(cards[::2], cards[1::2]))
    top = sorted(owned.values(), key=lambda r: (-r["stargazers_count"], r["name"]))[:3]
    leaders = [link(r, r["name"]) + f' ({r["stargazers_count"]} stars)' for r in top]
    rows.extend(["", "**Most starred** · " + " · ".join(leaders)])
    start, end = "<!-- gallery -->", "<!-- /gallery -->"
    if source.count(start) != 1 or source.count(end) != 1 or source.index(start) > source.index(end):
        raise ValueError("Expected one gallery region")
    return source.split(start)[0] + start + "\n" + "\n".join(rows) + "\n" + end + source.split(end)[1]
