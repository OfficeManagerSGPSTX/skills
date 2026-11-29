#!/usr/bin/env python3
"""Deed check helper for the USVI Recorder of Deeds (CountyFusion), guest login only.

Agents normally do these steps in their own browser with Claude in Chrome. Use this script when
code execution can reach countyfusion6.kofiletech.us. Needs Playwright with Chromium
(set CHROMIUM_PATH if Chromium is not where Playwright expects it).

  python3 deeds.py name BOTHNER --island "ST CROIX"
  python3 deeds.py estate "NORTH GRAPETREE BAY" --plot 2-H --island "ST CROIX"
  python3 deeds.py name BOTHNER --open 2015004070 --out deed/

Searches print the results table as text (one line per document). --open saves every page of
that document as a PNG in --out, so you can read the legal description. Reference only, not
the official record: see references/recorder-of-deeds.md.
"""
import argparse
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

URL = "https://countyfusion6.kofiletech.us/countyweb/loginDisplay.action?countyname=USVI"


def frame(pg, name):
    for f in pg.frames:
        if f.name == name:
            return f
    return None


def login(p):
    kw = {"args": ["--no-sandbox"]}
    if os.environ.get("CHROMIUM_PATH"):
        kw["executable_path"] = os.environ["CHROMIUM_PATH"]
    b = p.chromium.launch(**kw)
    pg = b.new_context(viewport={"width": 1400, "height": 1200}).new_page()
    pg.goto(URL, wait_until="networkidle", timeout=60000)
    pg.evaluate("doGuestLogin(true)")  # the "Login as Guest" button
    pg.wait_for_load_state("networkidle")
    pg.wait_for_timeout(2500)
    disc = next(f for f in pg.frames if "disclaimer" in f.url)
    disc.get_by_role("button", name="Accept").first.click()  # reference-only disclaimer
    pg.wait_for_timeout(4000)
    for f in pg.frames:
        link = f.get_by_text("Search Public Records", exact=True)
        if link.count():
            link.first.click()
            break
    pg.wait_for_timeout(5000)
    return b, pg


def set_island(crit, island):
    crit.evaluate(f"()=>$('#MUNI').combobox('setValue', {json.dumps(island)})")
    crit.page.wait_for_timeout(2500)


def run_search(pg):
    frame(pg, "dynSearchFrame").click("#imgSearch")
    pg.wait_for_timeout(8000)
    res = frame(pg, "resultFrame")
    head = res.inner_text("body").strip().replace("\n", " ") if res else ""
    if "No documents were found" in (frame(pg, "criteriaframe").inner_text("body") if frame(pg, "criteriaframe") else ""):
        print("No documents found.")
        return
    lst = frame(pg, "resultListFrame")
    if not lst:
        print(head[:500])
        return
    rows = lst.evaluate(
        """()=>[...document.querySelectorAll('tr')].map(tr=>[...tr.querySelectorAll('td')].map(td=>td.innerText.trim().replace(/\\s+/g,' ')))
               .filter(c=>c.length>10 && /^\\d{8,}/.test(c[1]||c[0]||''))"""
    )
    print(head[:300])
    print("Doc # | party 1 | party 2 | type | recorded | estate | qtr | plot | island")
    seen = set()
    import re
    for c in rows:
        cells = [x.rstrip(" +") for x in c if x not in ("", "1", "2")]
        if not re.fullmatch(r"\d{8,}", cells[0] if cells else ""):
            continue  # skip the merged duplicate cell the table also returns
        line = " | ".join(cells[:9])
        if line not in seen:
            seen.add(line)
            print(line)


def open_doc(pg, docnum, out):
    lst = frame(pg, "resultListFrame")
    lst.get_by_text(docnum, exact=True).first.click()
    pg.wait_for_timeout(9000)
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    info = frame(pg, "docInfoFrame")
    if info:
        (out / f"{docnum}-info.txt").write_text(info.inner_text("body"))
    viewer = frame(pg, "docImgViewFrame")
    total = viewer.evaluate("()=>{const m=document.body.innerText.match(/of\\s+(\\d+)/);return m?+m[1]:1}")
    for page in range(1, total + 1):
        if page > 1:
            viewer.evaluate("()=>nextPage()")  # the viewer's own next-page button
            pg.wait_for_timeout(4000)
        pg.screenshot(path=str(out / f"{docnum}-p{page}.png"), full_page=True)
    print(f"Saved {total} page(s) of {docnum} to {out}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("name")
    n.add_argument("name")
    e = sub.add_parser("estate")
    e.add_argument("estate", help="exactly as in the site's estate list, e.g. NORTH GRAPETREE BAY")
    e.add_argument("--plot", default="", help="with dashes, e.g. 2-H (wildcard added by the site)")
    for s in (n, e):
        s.add_argument("--island", default="ST CROIX", choices=["ST CROIX", "ST THOMAS"])
        s.add_argument("--open", help="document number to open and save page images of")
        s.add_argument("--out", default="deed")
    a = ap.parse_args()

    with sync_playwright() as p:
        b, pg = login(p)
        if a.cmd == "estate":
            frame(pg, "dynSearchFrame").get_by_text("Condo / Estate", exact=True).first.click()
            pg.wait_for_timeout(4000)
        crit = frame(pg, "criteriaframe")
        set_island(crit, a.island)
        if a.cmd == "name":
            crit.evaluate(f"()=>$('#allNames').textbox('setValue', {json.dumps(a.name)})")
        else:
            estates = [d["value"] for d in crit.evaluate("()=>$('#LBS_LGL_ADDL_INDEX2').combobox('getData')")]
            if a.estate not in estates:
                close = [x for x in estates if a.estate.split()[0] in x]
                sys.exit(f"Estate '{a.estate}' is not in the site's list. Close matches: {close[:15]}")
            crit.evaluate(f"()=>$('#LBS_LGL_ADDL_INDEX2').combobox('setValue', {json.dumps(a.estate)})")
            if a.plot:
                crit.evaluate(f"()=>$('#LBS_LGL_ADDL_INDEX5').textbox('setValue', {json.dumps(a.plot)})")
        run_search(pg)
        if a.open:
            open_doc(pg, a.open, a.out)
        b.close()


if __name__ == "__main__":
    main()
