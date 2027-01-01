import html, pathlib, re, sys, urllib.request

PAGES = {
    "cdfw": "https://wildlife.ca.gov/Fishing/Ocean/Regulations/Inseason",
    "noaa": "https://fisheries.noaa.gov/rules-and-announcements/bulletins?field_region_vocab_target_id%5B1000001121%5D=1000001121&field_species_vocab_target_id=&sort_by=created&title=",
}

def text_of(page):
    page = re.sub(r"(?is)<(script|style|nav|header|footer).*?</\1>", " ", page)
    page = re.sub(r"<[^>]+>", "\n", page)
    return [" ".join(l.split()) for l in html.unescape(page).splitlines() if len(l.split()) > 3]

report, failed = [], False
pathlib.Path("snapshots").mkdir(exist_ok=True)
for name, url in PAGES.items():
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (rule-change checker)"})
        lines = text_of(urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "replace"))
        if len(lines) < 10:
            raise ValueError("page looks empty or blocked")
    except Exception as e:
        print(f"FAILED {name}: {e}")
        failed = True
        continue
    snap = pathlib.Path("snapshots") / f"{name}.txt"
    if snap.exists():
        old = set(snap.read_text(encoding="utf-8").splitlines())
        new = [l for l in lines if l not in old]
        gone = old - set(lines)
        if new or gone:
            report.append(f"## {name} changed\n{url}\n\nNew text:\n" + "\n".join(f"- {l}" for l in new[:40]))
    snap.write_text("\n".join(lines), encoding="utf-8")

if report:
    pathlib.Path("report.md").write_text("\n\n".join(report), encoding="utf-8")
sys.exit(1 if failed else 0)
