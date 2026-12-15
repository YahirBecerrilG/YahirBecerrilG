"""Actualiza las tarjetas del perfil con datos públicos. Solo usa Python estándar."""
from collections import Counter
from datetime import date, timedelta, datetime, timezone
from html import escape
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import re
import textwrap
import time
from urllib.request import Request, urlopen
from xml.etree import ElementTree as ET

USER = "YahirBecerrilG"
ASSETS = Path(__file__).resolve().parents[2] / "assets"
API = "https://api.github.com/"
MONTHS = "ene feb mar abr may jun jul ago sep oct nov dic".split()
TODAY = datetime.now(timezone(timedelta(hours=-6))).date()


def fetch(url):
    headers = {"User-Agent": "YahirBecerrilG-profile", "Accept-Language": "en-US"}
    if url.startswith(API) and os.environ.get("GH_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=20) as response:
                return response.read().decode("utf-8")
        except OSError:
            if attempt == 2:
                raise
            time.sleep(3 * (attempt + 1))


def api(path):
    return json.loads(fetch(API + path))


def count(kind, extra=""):
    data = api(f"search/{kind}?q=author:{USER}{extra}&per_page=1")
    if data["incomplete_results"]:
        raise ValueError("Respuesta incompleta de GitHub")
    return data["total_count"]


class Calendar(HTMLParser):
    """Relaciona cada casilla del calendario público con su texto de accesibilidad."""
    def __init__(self):
        super().__init__()
        self.days, self.amounts, self.key = {}, {}, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td" and "data-date" in attrs:
            self.days[attrs["id"]] = date.fromisoformat(attrs["data-date"])
        if tag == "tool-tip":
            self.key = attrs.get("for")

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.key = None

    def handle_data(self, data):
        if self.key:
            match = re.match(r"(No|[0-9,]+) contributions? on ", data.strip())
            if match:
                value = match.group(1)
                self.amounts[self.key] = 0 if value == "No" else int(value.replace(",", ""))


def history(start):
    result = {}
    for year in range(start.year, TODAY.year + 1):
        cal = Calendar()
        cal.feed(fetch(f"https://github.com/users/{USER}/contributions?from={year}-01-01&to={year}-12-31"))
        for key, day in cal.days.items():
            if start <= day <= TODAY:
                result[day] = cal.amounts[key]
    if len(result) != (TODAY - start).days + 1:
        raise ValueError("Faltan fechas en el calendario de GitHub")
    return dict(sorted(result.items()))


def summary():
    repos, languages = [], Counter()
    page = 1
    while True:
        items = api(f"users/{USER}/repos?per_page=100&page={page}")
        repos.extend(r for r in items if not r["fork"] and not r["private"])
        if len(items) < 100:
            break
        page += 1
    for repo in repos:
        if repo["language"]:
            languages.update(api("repos/" + repo["full_name"] + "/languages"))
    stats = [
        ("Repositorios propios", len(repos)),
        ("Estrellas recibidas", sum(r["stargazers_count"] for r in repos)),
        ("Commits públicos", count("commits")),
        ("Pull requests", count("issues", "+type:pr")),
        ("Issues", count("issues", "+type:issue")),
    ]
    if not languages:
        raise ValueError("No se recibieron datos de lenguajes")
    return stats, languages


def label(x, y, content, size=15, color="#ffdedb", weight=400, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
            f'fill="{color}" text-anchor="{anchor}">{escape(str(content))}</text>')


def card(w, h, title, body):
    doc = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">
<title>{escape(title)}</title>
<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="#110609" stroke="#972f32" stroke-width="2"/>
<g font-family="Segoe UI, Ubuntu, Arial, sans-serif">
{body}
</g></svg>
"""
    ET.fromstring(doc)
    return doc


def graph(days):
    first = TODAY - timedelta(days=364)
    values = [days.get(first + timedelta(days=i), 0) for i in range(365)]
    # La primera semana tiene un día extra para incluir los 365 días.
    weeks = [sum(values[:8])] + [sum(values[i:i+7]) for i in range(8, 365, 7)]
    top = max(max(weeks), 4)
    body = label(30, 39, "Contribuciones por semana", 23, "#ff7974", 700)
    body += label(870, 39, f"{sum(weeks)} en los últimos 365 días", 18, "#ffdedb", 600, "end")
    for i in range(4):
        y = 166 - i * 33
        body += f'<path d="M30 {y}H870" stroke="#49232a" stroke-dasharray="3 5"/>'
    for i, n in enumerate(weeks):
        x, height = 34 + i * 16.25, round(100 * n / top)
        color = "#ff8278" if n == top else "#df4644" if n else "#683036"
        body += f'<rect x="{x}" y="{166-max(4,height)}" width="11" height="{max(4,height)}" rx="2" fill="{color}"/>'
        if n and (n >= top * .5 or i == 51):
            body += label(x+5, 160-height, n, 13, "#ffc2ba", 600, "middle")
        if i in (0, 8, 17, 26, 35, 44, 51):
            d = TODAY - timedelta(weeks=51-i)
            body += label(x+5, 193, f"{d.day} {MONTHS[d.month-1]}", 15, "#e5afac", 500, "middle")
    return card(900, 214, "Actividad de los últimos 365 días", body)


def metrics(stats):
    body = label(24, 35, "GitHub público", 22, "#ff7974", 700)
    body += label(410, 34, TODAY.strftime("%d/%m/%Y"), 14, "#daa6a5", 500, "end")
    for i, (title, n) in enumerate(stats):
        y = 73 + i * 30
        body += f'<rect x="25" y="{y-10}" width="8" height="8" fill="#ee5555"/>'
        body += label(46, y, title, 17)
        body += label(410, y, n, 18, "#fff4f2", 700, "end")
    return card(435, 218, "Estadísticas públicas de GitHub", body)


def langs(counter):
    colors = ["#ff625f", "#ff9772", "#ffd080", "#ea8dbc", "#ae9bf5", "#7fcfc1"]
    body = label(24, 35, "Lenguajes más usados", 22, "#ff7974", 700)
    x = 24
    for i, (language, n) in enumerate(counter.most_common(6)):
        fraction = n / counter.total()
        width = round(fraction * 386, 2)
        body += f'<rect x="{x:.2f}" y="57" width="{width}" height="12" fill="{colors[i]}"/>'
        x += width
        left, y = 24 + 200 * (i // 3), 107 + 39 * (i % 3)
        body += f'<circle cx="{left+5}" cy="{y-5}" r="5" fill="{colors[i]}"/>'
        body += label(left+18, y, language, 15 if len(language)<13 else 12)
        body += label(left+185, y, f"{fraction:.1%}".replace(".", ","), 15, "#ffd1cb", 600, "end")
    return card(435, 218, "Lenguajes por volumen de código en repositorios propios", body)


def streak(days):
    best = current = 0
    for d, n in days.items():
        if d == TODAY and not n:
            break
        current = current + 1 if n else 0
        best = max(best, current)
    body = '<path d="M300 22v68M600 22v68" stroke="#6b3033"/>'
    for x, n, title in [(150,sum(days.values()),"Contribuciones totales"),
                        (450,current,"Racha actual"),(750,best,"Racha más larga")]:
        unit = "" if x == 150 else (" día" if n == 1 else " días")
        body += label(x, 51, str(n)+unit, 32, "#ff7974", 700, "middle")
        body += label(x, 82, title, 18, "#ffd9d6", 600, "middle")
    return card(900, 110, "Contribuciones y rachas desde la creación de la cuenta", body)


def quote():
    data = fetch("https://quotes-github-readme.vercel.app/api?type=horizontal&theme=radical")
    if len(data) > 50000 or "<!DOCTYPE" in data.upper():
        raise ValueError("Formato de cita no válido")
    root = ET.fromstring(data)
    phrase = root.findtext(".//{*}h3", "").strip()
    by = root.findtext(".//{*}p", "").lstrip(" -–—").strip()
    if not (5 < len(phrase) < 300 and 1 < len(by) < 60):
        raise ValueError("La cita está incompleta")
    lines = textwrap.wrap("“" + phrase + "”", 74)
    body = "".join(label(450, 32+i*25, line, 18, "#ffe3db", 400, "middle") for i,line in enumerate(lines))
    body += label(450, 37+25*len(lines), "— " + by, 16, "#ff847b", 600, "middle")
    return card(900, 57+25*len(lines), "Cita de programación", body)


def main():
    created = datetime.fromisoformat(api("users/" + USER)["created_at"]).astimezone(
        timezone(timedelta(hours=-6))).date()
    days = history(created)
    stats, languages = summary()
    cards = {"actividad":graph(days), "estadisticas":metrics(stats),
             "lenguajes":langs(languages), "racha":streak(days)}
    try:
        cards["frase"] = quote()
    except (OSError, ValueError, ET.ParseError):
        print("Se conserva la última cita disponible.")
    for name, svg in cards.items():
        (ASSETS / (name+".svg")).write_text(svg, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
