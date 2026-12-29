"""Generate the README's two animated SVGs from one GitHub calendar."""
from datetime import date, timedelta
from pathlib import Path
import json
import os
import urllib.request
import xml.etree.ElementTree as ET

from scene import banner

ASSETS = Path(__file__).resolve().parents[1] / 'assets'
QUERY = """query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}"""
COLORS = ('#25274a', '#414483', '#7779dc', '#37bad4', '#61f6d2')


def fetch_days():
    body = {"query": QUERY, "variables": {"login": os.environ["GITHUB_REPOSITORY_OWNER"]}}
    request = urllib.request.Request(
        "https://api.github.com/graphql", data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Content-Type": "application/json", "User-Agent": "profile-calendar"})
    with urllib.request.urlopen(request, timeout=25) as response:
        result = json.load(response)
    if result.get("errors"):
        raise RuntimeError(result["errors"][0]["message"])
    weeks = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(date.fromisoformat(d["date"]), d["contributionCount"])
            for w in weeks for d in w["contributionDays"]]
    if not 365 <= len(days) <= 367 or any(
            type(n) is not int or n < 0 or day != days[0][0] + timedelta(i)
            for i, (day, n) in enumerate(days)):
        raise ValueError("Expected a complete, ordered contribution calendar")
    return days


def label(x, y, value, size=16, color='#bac2e6', align='start'):
    return (f'<text x="{x}" y="{y}" text-anchor="{align}" fill="{color}" '
            f'font-size="{size}">{value}</text>')


def trend(days):
    # Plot the past 12 seven-day periods, ending on the last calendar date.
    series = [sum(n for _, n in days[i:i+7]) for i in range(len(days)-84, len(days), 7)]
    peak = max(max(series), 1)
    points = ' '.join(f'{613+23*i},{115-round(39*n/peak)}' for i,n in enumerate(series))
    return f"""<polygon points="613,119 {points} 866,119" fill="url(#area)"/>
<polyline points="{points}" fill="none" stroke="#61f6d2" stroke-width="3" stroke-linejoin="round"/>
<circle cx="866" cy="{115-round(39*series[-1]/peak)}" r="4" fill="#ffb658"/>"""


def dashboard(days=None, demo=False):
    status = 'SAMPLE DATA' if demo else (days[-1][0].isoformat() + ' UTC' if days else 'AWAITING FIRST SYNC')
    svg = [f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="344" viewBox="0 0 900 344" role="img">
<title>GitHub activity · {status}</title>
<defs><linearGradient id="area" x2="0" y2="1">
<stop stop-color="#4ee2dc" stop-opacity=".38"/><stop offset="1" stop-color="#4ee2dc" stop-opacity=".03"/>
</linearGradient></defs>
<style>
text {{font-family:ui-monospace,monospace;font-weight:bold}}
@keyframes patrol {{0%,4% {{transform:translateX(0)}} 96%,100% {{transform:translateX(805px)}}}}
@keyframes turn {{50% {{transform:translateX(45px) scaleX(-1)}}}}
@keyframes step {{50% {{transform:translateY(-2px)}}}}
@media (prefers-reduced-motion:no-preference) {{
.walk {{animation:patrol 18s linear infinite alternate}}
.face {{animation:turn 36s steps(1,end) infinite}}
.paws {{animation:step .44s steps(1,end) infinite}}
}}
</style>
<rect width="900" height="344" fill="#12142e" rx="12"/>
<path d="M24 42H876 M24 181H876 M218 62V119 M404 62V119 M580 62V119" stroke="#373b64" stroke-width="1.5"/>"""]
    add = svg.append
    add(label(24,31,'GITHUB ACTIVITY',19,'#fff3cf'))
    add(label(876,31,status,16,'#ffb658' if demo else '#a8b2df','end'))
    counts = [n for _,n in days] if days else []
    metrics = [(24, 'CONTRIBUTIONS', sum(counts), '#61f6d2'),
               (240, 'ACTIVE DAYS', sum(n>0 for n in counts), '#abaaff'),
               (426, 'LAST 7 DAYS', sum(counts[-7:]), '#ffb658')]
    for x, name, value, color in metrics:
        add(label(x,75,name))
        add(label(x,116,f'{value:,}' if days else '—',34,color))
    add(label(610,64,'12 WEEKS',15))
    if days:
        add(trend(days))
    else:
        add('<path d="M613 115H866" stroke="#64669f" stroke-dasharray="5 4"/>')
    add("""<g transform="translate(24 143)"><g class="walk"><g class="face">
<path fill="#ff913c" d="M0 9h6v12h5v-4h9V3h4v3h4v4h8V6h4V3h4v23h-5v6H10v-5H4v-4H0z"/>
<path fill="#bc4422" d="M12 17h4v6h-4zM27 10h4v5h-4zM34 10h3v5h-3z"/>
<path fill="#ffedca" d="M26 23h18v5H33v4H23v-4h3zM0 9h6v5H0z"/>
<path fill="#50e9ff" stroke="#090e2b" stroke-width="2" d="M21 14h24v9H21z"/>
<path fill="#090e2b" d="M28 16h3v5h-3zM39 16h3v5h-3zM34 24h4v2h-4z"/>
<path class="paws" fill="#ffedca" d="M10 31h7v6h-7zM31 31h7v6h-7z"/>
<path fill="#ff913c" d="M18 31h5v5h-5zM25 31h5v5h-5z"/>
</g></g></g>""")
    offset = (days[0][0].weekday()+1)%7 if days else 0
    grid = counts or [0]*371
    pitch = 852 / ((offset+len(grid)+6)//7)
    for i, n in enumerate(grid, offset):
        col, row = divmod(i, 7)
        level = sum(n>=limit for limit in (1,3,6,10))
        add(f'<rect x="{24+col*pitch:.2f}" y="{191+row*16}" width="{pitch-3:.2f}" height="13" rx="2" fill="{COLORS[level]}"/>')
    dates = f'{days[0][0]:%Y.%m.%d} – {days[-1][0]:%Y.%m.%d}' if days else 'GITHUB CONTRIBUTIONS'
    add(label(24,325,dates,15))
    for i, text in enumerate(('0','1+','3+','6+','10+')):
        x = 560 + 66*i
        add(f'<rect x="{x}" y="313" width="12" height="12" rx="2" fill="{COLORS[i]}"/>')
        add(label(x+18,325,text,15))
    return '\n'.join(svg) + '\n</svg>\n'


def graphics(days=None, demo=False):
    recent = [n for _,n in days[-7:]] if days else None
    result = {'banner.svg': banner(recent), 'activity.svg': dashboard(days, demo)}
    for markup in result.values():
        ET.fromstring(markup)
    return result


if __name__ == '__main__':
    for filename, content in graphics(fetch_days()).items():
        (ASSETS / filename).write_text(content, encoding='utf-8')
