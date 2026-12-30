"""Build the three static and offline editions from the same verified records."""

import argparse
from base64 import b64encode
from hashlib import sha256
from html import escape as esc
import json
from pathlib import Path

from clocks import ROOT, PROFILES, compact, load, require, base_of, transcript
from verify import verify

SITE = "https://prcrecluse.github.io/fatepal-devkit/"
LAB = "https://prcrecluse.github.io/fatepal/"
HOME = "https://github.com/PRCrecluse/fatepal-devkit"
REPO = "https://github.com/PRCrecluse/fatepal"
UPSTREAM = "https://github.com/openfate-ai/openfate-mcp/tree/610e1ede20f245992b64cdfe11660e7d6a124d74"
PAIRS = REPO + "/blob/bbbbe519305ea80e901f11c5872240ac7c930d85/data/pairs.jsonl"
TOOLS = REPO + "/releases/tag/local-guide-v1.0.0"
SOURCE = HOME + "/blob/main/mcp-clocks/README.md"
KIT = HOME + "/releases/download/v1.1.0/FatePal-MCP-Clocks-1.1.0.zip"
CC = "https://creativecommons.org/licenses/by/4.0/"
LANGS = {"en": ("English", "", "en/"), "zh-CN": ("简体", "zh-cn/", ""), "zh-TW": ("繁體", "zh-tw/", "zh-tw/")}
DEMOS = ["FPX-025-B", "beijing-2", "FPX-001-A", "new-york-1", "FPX-026-B"]
CITIES = dict(zip("new-york beijing taipei sapporo busan ho-chi-minh jakarta berlin cuiaba las-palmas brest naples".split(),
                  ["", "zh-cn/", "zh-tw/", "ja/", "ko/", "vi/", "id/", "de/", "pt-br/", "es/", "fr/", "it/"]))
CREDIT = ("FatePal contributors · FatePal Chart Pairs 1.0.0 and Local Tools 1.0.0 · OpenFate Engineering, "
          "OpenFate, SylarLong and iztro contributors, 6tail, Don Cross · CC BY 4.0")
LOGO = """<svg aria-hidden="true" viewBox="0 0 40 40" fill="none"><circle cx="20" cy="20" r="19" fill="#123e37"/>
<circle cx="20" cy="20" r="13.5" stroke="#b5dacc"/><path d="M20 5V9M20 31V35M5 20H9M31 20H35M20 10V20L27 24" stroke="#fffbef" stroke-width="2" stroke-linecap="round"/>
<circle cx="20" cy="20" r="2.5" fill="#f4c17b"/><path d="M10 27L30 13" stroke="#f4c17b" stroke-width="1.45"/></svg>"""


def script_data(x):
    return compact(x).replace("<", "\\u003c").replace("&", "\\u0026")


def integrity(source):
    return b64encode(sha256(source.encode()).digest()).decode("ascii")


def read_text(name):
    return (ROOT / "web" / name).read_text(encoding="utf-8")


def button(action, label, cls=""):
    return f'<a class="action {cls}" href="{esc(action)}">{esc(label)}</a>'


def region(text, tag):
    return f'<section id="{tag}">{text}</section>'


def html_table(heads, values, name):
    head = "".join(f'<th scope="col">{esc(k)}</th>' for k in heads)
    tr = "".join("<tr>" + "".join(f"<td>{esc(str(x))}</td>" for x in row) + "</tr>" for row in values)
    return (f'<div tabindex="0" class="scroll" role="region" aria-label="{esc(name)}">'
            f'<table class="summary"><thead><tr>{head}</tr></thead><tbody>{tr}</tbody></table></div>')


def md_table(heads, rows):
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in [heads, ["---"] * len(heads), *rows])


def render(lang, matrix, refs, stats):
    t = json.loads(read_text(lang + ".json"))
    _, slug, official = LANGS[lang]
    url = SITE + slug
    relative = "../" if slug else "./"
    guide = "https://fatepal.ai/" + official + "developers"
    titles = {k: json.loads(read_text(k + ".json"))["title"] for k in LANGS}
    prompt = t["prompt"].replace("{url}", url)
    links = [("FatePal Chart Pairs", PAIRS), ("FatePal Local Tools 1.0.0", TOOLS),
             ("OpenFate MCP 0.8.0", UPSTREAM), ("CC BY 4.0", CC),
             ("NOTICE", SITE + "NOTICE.md"), (t["site"], guide)]
    downloads = [(t["csv"], "data/settings.csv"), (t["refs"], "data/references.csv"),
                 ("Parquet", "data/settings.parquet"), ("JSONL", "data/settings.jsonl"),
                 ("JSON", "data/summary.json")]
    sections = [("compare", t["open"]), ("profiles", t["runs"]), ("export", t["export"]),
                ("method", t["guide"]), ("examples", t["sample"]), ("faq", t["faq"]), ("sources", t["attribution"])]
    schema = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebApplication", "@id": url + "#compare", "name": "FatePal · " + t["short"],
             "url": url, "inLanguage": lang, "applicationCategory": "DeveloperApplication",
             "isAccessibleForFree": True, "softwareVersion": "1.1.0", "operatingSystem": "Any",
             "description": t["description"], "isBasedOn": {"@id": SITE + "#method"}},
            {"@type": "Dataset", "@id": SITE + "#method", "identifier": "fatepal-mcp-clocks-1.1.0",
             "name": "FatePal MCP Clock Settings", "description": t["method"], "url": SITE,
             "version": "1.1.0", "license": CC, "isAccessibleForFree": True,
             "creator": {"@type": "Organization", "name": "FatePal contributors", "url": HOME},
             "isBasedOn": [PAIRS, TOOLS, UPSTREAM], "citation": SOURCE,
             "distribution": [{"@type": "DataDownload", "contentUrl": SITE + "data/settings." + suffix,
                               "encodingFormat": mime} for suffix, mime in
                              [("csv", "text/csv"), ("jsonl", "application/x-ndjson"),
                               ("parquet", "application/vnd.apache.parquet")]]},
            {"@type": "FAQPage", "@id": url + "#faq", "url": url + "#faq", "inLanguage": lang,
             "mainEntity": [{"@type": "Question", "name": q, "url": url + f"#q{i}",
                             "acceptedAnswer": {"@type": "Answer", "text": a}}
                            for i, (q, a) in enumerate(t["faqs"], 1)]}
        ]
    }
    def profile_name(p):
        return t[p.split("_")[0]] + " · " + p[-2:] + ":00"
    counts = []
    for heading, field in zip(t["bothRows"], ("case_differences", "unique_differences")):
        row = stats[field]
        counts.append([heading, sum(row.values()), *[row[k] for k in ("bazi_only", "ziwei_only", "both", "same")]])
    k = DEMOS[0]
    ref = refs[k]
    group = ref["input_id"]
    a = matrix[group, ref["profile"]]
    b = matrix[group, "civil_23"].copy()
    for field in ("pillars", "bazi_clock", "onset_status"):
        b[field] = matrix[group, "solar_23"][field]
    profiles = []
    for p in PROFILES:
        obj = matrix[group, p]
        profiles.append([profile_name(p), obj["pillars"], obj["bazi_clock"][11:], obj["ziwei_clock"][11:],
                         obj["ziwei_date"], obj["life"] + " / " + obj["body"]])
    titles_grid = [t["settings"], t["pillars"], t["bTime"], t["zTime"], t["date"], t["life"] + " / " + t["body"]]
    stories = list(zip(["FPX-025-B", "beijing-2", "FPX-026-B"], t["stories"]))
    samples = "".join(f'<div class="story"><a data-example="{item}" href="#{item}">{item}</a><p>{esc(body)}</p></div>'
                      for item, body in stories)
    faq = "".join(f'<details id="q{i}"><summary>{esc(q)}</summary><p>{esc(body)}</p></details>'
                  for i, (q, body) in enumerate(t["faqs"], 1))
    guidebar = "".join(f'<a href="#{key}">{esc(label)}</a>' for key, label in sections)
    chips = "".join(f'<button data-example="{demo}" aria-pressed="{str(demo==k).lower()}">{esc(title)}</button>'
                    for demo, title in zip(DEMOS, t["buttons"]))
    language_links = ""
    alternates = ""
    for key, (title, dest, _) in LANGS.items():
        path = relative + dest + "index.html"
        current = ' aria-current="page"' if key == lang else ""
        language_links += (f'<a data-language="{path}" hreflang="{key}" href="{path}"'
                           f' lang="{key}" title="{esc(titles[key])}"{current}>{esc(title)}</a>')
        alternates += f'<link rel="alternate" hreflang="{key}" href="{SITE}{dest}">'
    filters = "".join(f'<option value="{v}">{esc(t[v])}</option>' for v in ("all","changed","bazi_only","ziwei_only","both","same"))
    def card(row, prefix, heading, sub):
        heads = list(map(esc, t["heads"]))
        if lang == "en":
            heads[1] = '<span class="full-month">Month</span><abbr title="Month" aria-label="Month">Mo</abbr>'
        pillars = "".join(f'<div class="pillar"><span>{heads[i]}</span><b id="{prefix}p{i}">{esc(value)}</b></div>'
                          for i, value in enumerate(row["pillars"].split()))
        fields = [("bazi","bTime",row["bazi_clock"].replace("T"," ")), ("ziwei","zTime",row["ziwei_clock"].replace("T"," ")),
                  ("date","date",row["ziwei_date"]), ("life","life",row["life"]), ("body","body",row["body"]),
                  ("cycle","onset",t["available" if row["onset_status"]=="CALCULATED" else "missing"])]
        detail = ""
        for code, key, value in fields:
            css = "positions" if key in ("life","body") else ""
            detail += f'<div class="{css}"><dt>{esc(t[key])}</dt><dd id="{prefix}{code}">{esc(value)}</dd></div>'
        return (f'<article class="card"><h3>{esc(heading)}</h3><div class="sub">{esc(sub)}</div>'
                f'<div class="pillars" aria-label="{esc(t["pillars"])}">{pillars}</div><dl>{detail}</dl></article>')
    head = "".join(f'<th scope="col">{esc(s)}</th>' for s in titles_grid)
    body = ""
    for p, row in zip(PROFILES, profiles):
        style = "selected" if p==ref["profile"] else ""
        cells = "".join(f"<td>{esc(value)}</td>" for value in row[1:])
        body += (f'<tr class="{style}" data-profile="{p}" id="row-{p}"><th scope="row">'
                 f'<span class="static-row">{esc(row[0])}</span><button aria-pressed="{str(bool(style)).lower()}">{esc(row[0])}</button></th>{cells}</tr>')
    table = (f'<div class="scroll" tabindex="0" role="region" aria-label="{esc(t["runs"])}"><table id="grid">'
             f'<thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>')
    def switch(title, opts):
        segments = "".join(f'<button aria-pressed="{str(key in ref["profile"]).lower()}" data-option="{key}">{esc(value)}</button>' for key, value in opts)
        return f'<fieldset><legend>{esc(title)}</legend><div class="switch">{segments}</div></fieldset>'
    clock_opts = switch(t["clock"], [("civil",t["civil"]),("solar",t["solar"])])
    day_opts = switch(t["day"], [("00","00:00"),("23","23:00")])
    raw = "".join(button(relative+link, label) for label, link in downloads)
    sources = " · ".join(f'<a href="{esc(target)}">{esc(label)}</a>' for label, target in links)
    copy = lambda element, feedback: f'<button data-copy="{element}" data-feedback="{feedback}">{esc(t["copy"])}</button>'
    data = dict(labels=t, profiles=list(PROFILES), references=list(refs.values()), settings=list(matrix.values()),
                home=url, lang=lang, cityPages=CITIES)
    commands = "\n".join(compact(r) for r in transcript("fatepal", base_of(a), ref["profile"]))
    styles = read_text("style.css")
    script = read_text("app.js")
    require("</script" not in script.lower() and "</style" not in styles.lower(), "Check inline assets.")
    html = f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'sha256-{integrity(styles)}'; script-src 'sha256-{integrity(script)}'; base-uri 'none'; form-action 'none'">
<title>{esc(t['title'])} · FatePal MCP</title>
<meta name="description" content="{esc(t['description'])}"><meta name="robots" content="index,follow">
<link rel="canonical" href="{url}">{alternates}<link rel="alternate" hreflang="x-default" href="{SITE}">
<link rel="alternate" type="text/markdown" href="{url}index.md">
<meta property="og:type" content="website"><meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(t['title'])} · FatePal MCP"><meta property="og:description" content="{esc(t['description'])}">
<meta name="theme-color" content="#123e37"><link rel="icon" href="data:,">
<script type="application/ld+json">{script_data(schema)}</script>
<style>{styles}</style></head><body>
<header><div class="wrap">
<a class="brand" href="{guide}">{LOGO}<b>FatePal</b><small>{esc(t['short'])}</small></a>
<nav class="langs" aria-label="{esc(t['nav'])}">{language_links}<a href="{HOME}">GitHub ↗</a></nav>
</div></header>
<main class="wrap">
<div class="hero"><div><div class="tagline"><span class="kicker">{esc(t['top'])}</span>
<span class="edition">MCP &nbsp; / &nbsp; v1.1.0</span></div>
<h1>{esc(t['title'])}</h1><p>{esc(t['intro'])} <a href="#method">{esc(t['guide'])} ↓</a></p></div>
<div class="actions">{button('#export',t['export'],'primary')}{button('index.md',t['md'])}</div></div>
<noscript><p class="box">{esc(t["static"])} <a href="index.md">{esc(t["md"])}</a></p></noscript>
<section id="compare"><div class="studio">
<div class="panel">
<h2>{esc(t['open'])}</h2>
<div class="group"><label for="filter">{esc(t['filter'])}</label><select id="filter">{filters}</select></div>
<div class="group"><div class="row"><label for="pick">{esc(t['pick'])}</label>
<span id="count">371 / 371</span></div>
<div class="selection"><button id="prev" aria-label="{esc(t['previous'])}">‹</button>
<select id="pick"><option>{k}</option></select>
<button id="next" aria-label="{esc(t['next'])}">›</button></div></div>
<div class="divider"></div>
{clock_opts}{day_opts}
<div class="record"><span>{esc(t['caseLabel'])}</span><b id="recorded">{esc(profile_name(ref['profile']))}</b></div>
<button id="reset" disabled>{esc(t['reset'])}</button>
</div>
<div class="viewer">
<div class="tagline"><strong id="current">{k}</strong><span id="timestamp">{a['date']} · {a['time']} UTC+08:00</span></div>
<p id="details">{esc(t[a['gender']])} / {esc(t['latitude'])} {a['latitude']}° / {esc(t['longitude'])} {a['longitude']}°</p>
<div class="cards">
{card(a,'a',t['live'],t['explicitMeta'])}
{card(b,'b',t['untouched'],t['implicitMeta'])}
</div>
<div id="diff" aria-live="polite" data-kind="ziwei_only">
<strong id="statusKind">{esc(t['ziwei_only'])}</strong><span id="result">{esc(t['matchHead'])} {esc(t['lifeChange'])}</span></div>
<p id="missing" hidden>{esc(t['onsetNote'])}</p>
<p class="fine">{esc(t['controlsNote'])}</p>
<div class="actions"><button id="save-case" class="primary">{esc(t['download'])}</button>
<button data-copy="copyUrl" data-feedback="status">{esc(t['address'])}</button>
<a id="source" href="{LAB}{slug}case-rows/#{k}">{esc(t['tableLink'])} ↗</a></div>
<span id="status" role="status" class="feedback"></span>
<input id="copyUrl" aria-label="{esc(t['address'])}" value="{url}#{k}" readonly hidden>
</div></div>
<div class="examples"><span>{esc(t['examples'])}</span>{chips}</div>
</section>
<div class="article-grid">
<aside><h3>{esc(t['contents'])}</h3><nav aria-label="{esc(t['contents'])}">{guidebar}
<a href="index.md">{esc(t['md'])} ↗</a></nav>
<div class="payload"><h3>{esc(t['agent'])}</h3><p id="prompt">{esc(prompt)}</p>
{copy("prompt","feedback")} <a href="#export">MCP ↓</a><span id="feedback" role="status" class="feedback"></span></div>
</aside>
<article class="paper">
<section id="profiles"><h2>{esc(t['runs'])}</h2>
<p>{esc(t['runsTip'])} <time id="utc">{a['utc'].replace('T',' ').replace('.000Z',' UTC')}</time></p>
{table}
<p class="fine"><code id="key">{group}</code> &nbsp;·&nbsp; <span id="chosenProfile">{esc(profile_name(ref['profile']))}</span></p>
<details><summary>{esc(t['sha'])}</summary>
<div class="hash"><span>{esc(t['live'])}</span><code id="asha">{a['ziwei_sha256']}</code>
<span>{esc(t['untouched'])}</span><code id="bsha">{b['ziwei_sha256']}</code></div></details>
</section>
<section id="export" class="code box"><h2>{esc(t['export'])}</h2><p>{esc(t['exportTip'])}</p>
<div class="row"><select id="server" aria-label="{esc(t['export'])}">
<option value="fatepal">FatePal Local 1.5.0</option><option value="openfate">OpenFate MCP 0.8.0</option></select>
<div class="actions">{copy("requests","notice")}<button class="primary" id="save-log">{esc(t['save'])}</button></div></div>
<span id="notice" role="status" class="feedback"></span>
<pre id="requests" tabindex="0">{esc(commands)}</pre>
<p class="fine">{esc(t['privacy'])} <a href="{SOURCE}">{esc(t['paper'])} ↗</a></p>
</section>
<section id="method"><h2>{esc(t['question'])}</h2><p>{esc(t['detail'])}</p>
<p>{esc(t['numbers'])}</p>
{html_table(t['totals'],counts,t["question"])}
<p>{esc(t['method'])}</p><p>{esc(t['contrast'])}</p>
<div class="actions">{raw}</div></section>
<section id="examples"><h2>{esc(t['sample'])}</h2>{samples}</section>
<section id="faq"><h2>{esc(t['faq'])}</h2>{faq}</section>
<section id="sources"><h2>{esc(t['attribution'])}</h2><p>{esc(t['credit'])}</p>
<p>{sources}</p><p id="credit">{esc(CREDIT)}</p>
<div class="actions">{button('#compare',t['again'],'primary')}{button(KIT,t['offline'])}{button(SOURCE,t['paper'])}</div></section>
</article></div></main>
<footer><div class="wrap"><span>{esc(t['scope'])}</span><a href="{HOME}">FatePal Developer Kit ↗</a></div></footer>
<script type="application/json" id="evidence">{script_data(data)}</script>
<script>{script}</script>
</body></html>
"""
    md = [f"# {t['title']} · FatePal MCP", t["intro"], t["description"],
          f"[{t['open']}]({url}#compare) · [{t['paper']}]({SOURCE}) · [{t['offline']}]({KIT})",
          f"## {t['contents']}", "\n".join(f"- [{label}]({url}#{tag})" for tag,label in sections),
          f"## {t['agent']}", prompt, f"## {t['open']} · [{k}]({url}#{k})",
          t["controlsNote"], t["stories"][0], f"[{t['tableLink']}]({LAB}{slug}case-rows/#{k})",
          f"## {t['runs']}", t["runsTip"] + " " + a["utc"], md_table(titles_grid,profiles),
          f"## {t['export']}", t["exportTip"], "```jsonl\n"+commands+"\n```", t["privacy"],
          f"## {t['question']}", t["detail"], t["numbers"], md_table(t["totals"],counts), t["method"], t["contrast"],
          " · ".join(f"[{label}]({SITE}{link})" for label,link in downloads), f"## {t['sample']}"]
    md.extend(f"[{item}]({url}#{item}) · {body}" for item,body in stories)
    md.append(f"## {t['faq']}")
    md.extend(f"### {q}\n\n{answer}" for q,answer in t["faqs"])
    md.extend([f"## {t['attribution']}",t["credit"]," · ".join(f"[{label}]({link})" for label,link in links),
               CREDIT,t["scope"],f"[{t['again']}]({url}#compare)"])
    return html,"\n\n".join(md)+"\n",t["title"]


def build(output):
    stats = verify()
    matrix, refs = load()
    require(not output.is_symlink(), "Select a regular folder.")
    files = {}
    sitemap = []
    llms = ["# FatePal MCP Clock Settings",
            "Compare 1,236 explicit civil and solar clock profiles for BaZi and Zi Wei Dou Shu.",
            "## Interactive examples"]
    for lang, (_, prefix, _) in LANGS.items():
        html, md, title = render(lang, matrix, refs, stats)
        files[prefix + "index.html"] = html.encode()
        files[prefix + "index.md"] = md.encode()
        sitemap.append(f"<url><loc>{SITE}{prefix}</loc></url>")
        llms.append(f"- [{title}]({SITE}{prefix}index.md)")
    files["sitemap.xml"] = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                            + "\n".join(sitemap) + "\n</urlset>\n").encode()
    llms.extend(["## Reproduction", f"- [CLI and methodology]({SOURCE})",
                 f"- [Run results]({SITE}data/settings.jsonl)",f"- [Case IDs]({SITE}data/references.jsonl)",
                 f"- [Summary]({SITE}data/summary.json)",f"- [Credit and licenses]({SITE}NOTICE.md)"])
    files["llms.txt"] = ("\n\n".join(llms)+"\n").encode()
    for key in ("settings.jsonl","settings.csv","settings.parquet","references.jsonl","references.csv","summary.json"):
        files["data/" + key] = (ROOT / "data" / key).read_bytes()
    files["NOTICE.md"] = (ROOT / "NOTICE.md").read_bytes()
    files[".nojekyll"] = b""
    for key, buf in files.items():
        full = output / key
        require(not full.is_symlink() and output.resolve() in full.resolve().parents, "Indirect output file.")
        full.parent.mkdir(exist_ok=True, parents=True)
        if full.exists():
            require(full.read_bytes()==buf, "Select a fresh output directory for changed files.")
        else:
            full.write_bytes(buf)
    print(len(files), "files verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist" / "site")
    build(parser.parse_args().output)
