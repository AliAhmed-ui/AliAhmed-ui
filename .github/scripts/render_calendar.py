"""Render the public GitHub contribution calendar without third-party packages."""

import json
import subprocess
from datetime import date, timedelta
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[2] / "assets/editorial/noir-calendar.svg"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionLevel contributionCount } }
      }
    }
  }
}
"""
LEVELS = ("NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE")
INK = ("#262728", "#78571e", "#aa791f", "#d99b1c", "#ffca3a")
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def render(calendar, *, animated=True):
    days = [day for week in calendar["weeks"] for day in week["contributionDays"]]
    if not 365 <= len(days) <= 371:
        raise ValueError("Expected a full year of contributions")
    dates = [date.fromisoformat(day["date"]) for day in days]
    start, end = dates[0], dates[-1]
    total = sum(day["contributionCount"] for day in days)
    if type(total) is not int or total != calendar["totalContributions"]:
        raise ValueError("Contribution total does not match daily counts")

    # GitHub weeks start on Sunday. Preserve leading and trailing partial weeks.
    offset = (start.weekday() + 1) % 7
    cells = [[] for _ in LEVELS]
    labels = []
    for n, (day, stamp) in enumerate(zip(days, dates)):
        if stamp != start + timedelta(days=n):
            raise ValueError("Calendar contains missing or out-of-order dates")
        week, row = divmod(offset + n, 7)
        x, y = 52 + week * 14, 84 + row * 14
        level = LEVELS.index(day["contributionLevel"])
        cells[level].append(f"M{x} {y}h11v11h-11Z")
        if n == 0 or stamp.day == 1:
            labels.append(f'<text x="{x}" y="71">{MONTHS[stamp.month - 1]}</text>')

    count = "contribution" if total == 1 else "contributions"
    years = str(end.year) if start.year == end.year else f"{start.year}–{end.year}"
    paths = "\n".join(f'<path id="cells{i}" d="{"".join(group)}"/>' for i, group in enumerate(cells))
    squares = "\n".join(f'<use xlink:href="#cells{i}" fill="{color}"/>' for i, color in enumerate(INK))
    months = "\n".join(labels[-12:])
    motion = (
        '<animateTransform attributeName="transform" type="translate" dur="9s" '
        'repeatCount="indefinite" values="-32 0;1024 0;1024 0" '
        'keyTimes="0;0.84;1" begin="-1.8s"/>'
    )
    layers = f'''<g class="motion" clip-path="url(#days)"><g>{motion}<use xlink:href="#beam"/></g></g>
<g class="motion" clip-path="url(#lit)"><g>{motion}
<path fill="#ffe4a1" opacity=".18" d="M-134 76H22l-54 112h-156Z"/>
<path fill="#fff1bb" opacity=".41" d="M-42 76H21l-54 112h-63Z"/>
<path fill="#fff3d5" opacity=".63" d="M2 76H21l-54 112h-19Z"/>
</g></g>
''' if animated else ''
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
    width="844" height="206" viewBox="0 0 844 206" role="img" aria-labelledby="tit des">
<title id="tit">{total} {count} in the last year</title>
<desc id="des">GitHub contributions from {start} to {end}. Brighter gold means more activity.</desc>
<style>@media (prefers-reduced-motion:reduce){{.motion{{display:none}}}}</style>
<defs>
<pattern id="grain" patternUnits="userSpaceOnUse" width="4" height="4"><path fill="#f3dfb2" d="M0 0h1v1H0zM2 2h1v1H2z"/></pattern>
{paths}
<clipPath id="days"><use xlink:href="#cells0"/></clipPath>
<clipPath id="lit"><use xlink:href="#cells1"/><use xlink:href="#cells2"/><use xlink:href="#cells3"/><use xlink:href="#cells4"/></clipPath>
<g id="beam">
<path fill="#ffe4a5" opacity=".046" d="M-104 76H33l-54 112h-137Z"/>
<path fill="#ffe4a5" opacity=".095" d="M-52 76H21l-54 112h-73Z"/>
<path fill="#ffe4a5" opacity=".115" d="M-11 76H21l-54 112h-32Z"/>
<path fill="#ffe4a5" opacity=".21" d="M12 76H21l-54 112h-9Z"/>
<path fill="#ffe4a5" opacity=".115" d="M29 76H33l-54 112h-4Z"/>
<path fill="url(#grain)" opacity=".58" d="M-98 76H-11l-54 112h-87Z"/>
<path fill="url(#grain)" opacity=".27" d="M-142 76H-98l-54 112h-44Z"/>
</g>
</defs>
<rect width="844" height="206" fill="#131415"/>
<g font-family="Georgia, 'Times New Roman', serif" font-style="italic" font-size="28" fill="#f4e9d1">
<text x="51" y="39"><tspan fill="#efbb3c">{total}</tspan> {count}</text>
<text x="790" y="39" text-anchor="end" font-size="23">{years}</text>
</g>
<g fill="#b8b5aa" font-family="Arial, Helvetica, sans-serif" font-size="13">
{months}
<g text-anchor="end" font-size="11">
<text x="35" y="108">M</text><text x="35" y="136">W</text><text x="35" y="164">F</text>
</g>
</g>
{squares}
{layers}</svg>
'''


if __name__ == "__main__":
    response = subprocess.check_output(
        ["gh", "api", "graphql", "-f", "login=AliAhmed-ui", "-f", f"query={QUERY}"]
    )
    data = json.loads(response)
    if data.get("errors"):
        raise RuntimeError("GitHub returned an incomplete response")
    calendar = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    OUTPUT.write_text(render(calendar), encoding="utf-8")
    OUTPUT.with_name("noir-calendar-still.svg").write_text(
        render(calendar, animated=False), encoding="utf-8"
    )
