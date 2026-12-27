"""Contribution calendar and weekly/monthly charts for the public README."""
from collections import Counter
from datetime import date, timedelta
from html import escape
import json
from pathlib import Path
import subprocess


def calendar_days():
    query = """
    query($name: String!) {
      user(login: $name) {
        contributionsCollection {
          contributionCalendar {
            weeks { contributionDays { date contributionCount } }
          }
        }
      }
    }
    """
    raw = subprocess.check_output(["gh", "api", "graphql", "-f", "query=" + query, "-f", "name=akramlatif"])
    weeks = json.loads(raw)["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(date.fromisoformat(d["date"]), d["contributionCount"])
            for week in weeks for d in week["contributionDays"]]


def streaks(days):
    if not days or any(b[0] - a[0] != timedelta(days=1) for a, b in zip(days, days[1:])):
        raise ValueError("Expected consecutive calendar days")
    current = longest = 0
    for _, count in days:
        current = current + 1 if count else 0
        longest = max(longest, current)
    return current, longest


def month_keys(end):
    month = end.year * 12 + end.month - 1
    return [date(i // 12, i % 12 + 1, 1) for i in range(month - 11, month + 1)]


def chart(days, repos):
    current, longest = streaks(days)
    start, end = days[0][0], days[-1][0]
    monthly, weekdays = Counter(), Counter()
    for day, count in days:
        monthly[day.replace(day=1)] += count
        weekdays[day.weekday()] += count
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="650" viewBox="0 0 1080 650">',
        '<title>Contribution activity and public repository history</title>',
        '<style>@media(prefers-color-scheme:light){rect:first-of-type[rx="18"],rect[rx="20"]{fill:#e9f3ff}'
        'text{fill:#102f52}rect[fill="#61e6de"],rect[fill="#60e3d9"]{fill:#118886}'
        'rect[fill="#294362"]{fill:#cbdff7}}</style>',
        '<rect width="1080" height="650" rx="20" fill="#0b1b32"/>',
        '<g font-family="DejaVu Sans,Arial,sans-serif">',
    ]

    def text(x, y, value, size=20, color="#bdd6f3", anchor="start"):
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
                   f'text-anchor="{anchor}">{escape(str(value))}</text>')

    text(36, 44, "CONTRIBUTION ACTIVITY", 22, "#66f3df")
    text(1044, 44, f"{start:%d %b %Y} - {end:%d %b %Y}", anchor="end")
    metrics = [(sum(monthly.values()), "contributions"), (current, "day streak"), (longest, "best streak (days)")]
    for index, (value, label) in enumerate(metrics):
        x = 36 + index * 345
        text(x, 101, value, 42, "#ffffff")
        text(x, 130, label, 22)

    # Draw back to front. Each column is one week, each row a weekday.
    sunday = start - timedelta(days=(start.weekday() + 1) % 7)
    peak = max(1, max(n for _, n in days))
    colors = ["#243e61", "#3066cc", "#4a97ff", "#27d5d7", "#8affdf"]
    for day, count in days:
        week, row = divmod((day - sunday).days, 7)
        x = 104 + week * 17 - row * 10
        y = 234 + week + row * 10
        ratio = (count / peak) ** 0.5
        height = 3 + round(84 * ratio)
        color = colors[0 if not count else min(4, 1 + int(4 * ratio))]
        out.append(f'<g transform="translate({x} {y-height})" fill="{color}">'
                   f'<title>{day}: {count}</title>'
                   f'<path d="M0 0l15 1 -8 8 -15 -1z"/>'
                   f'<path opacity=".55" d="M-8 8l15 1v{height}l-15 -1z"/>'
                   f'<path opacity=".32" d="M7 9l8 -8v{height}l-8 8z"/></g>')

    def bars(x, width, title, labels, values, color):
        text(x, 414, title, 20, "#ffffff")
        stride = width / len(values)
        peak = max(1, max(values))
        for i, (label, n) in enumerate(zip(labels, values)):
            left = x + i * stride
            h = max(1, 104 * n / peak)
            cx = round(left + stride * .37)
            out.append(f'<rect x="{left:.1f}" y="{568-h:.1f}" width="{stride*.74:.1f}" '
                       f'height="{h:.1f}" rx="3" fill="{color}"/>')
            text(cx, round(560-h), n, 15, anchor="middle")
            text(cx, 593, label, 16, anchor="middle")

    months = month_keys(end)
    bars(36, 426, "By month", [m.strftime("%b") for m in months],
         [monthly[m] for m in months], "#60e3d9")
    bars(484, 268, "By weekday", "MTWTFSS", [weekdays[i] for i in range(7)], "#639dff")
    created = [date.fromisoformat(r["created_at"][:10]) for r in repos if not r["private"] and not r["fork"]]
    bars(774, 276, "Public repos by month", [m.strftime("%b") for m in months[-6:]],
         [sum(d.replace(day=1) <= m for d in created) for m in months[-6:]], "#b19aff")
    text(36, 631, "Monthly totals include the current partial month. Repository history uses today's public projects.", 17)
    return "\n".join(out + ["</g></svg>", ""])


def publish(repos):
    svg = chart(calendar_days(), repos)
    Path("assets/activity.svg").write_bytes(svg.encode())
