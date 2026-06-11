#!/usr/bin/env python3
"""
Build site/data.js from the MRA workbook.
Runs in GitHub Actions (or any machine with Python + openpyxl).

Reads the Input sheet (shop-floor / bay jobs) and the Project Tasks sheet
(long-term project portfolio), and writes the JSON the dashboard reads.
"""
import json, os, re, datetime
import openpyxl

ROOT = os.path.dirname(os.path.abspath(__file__))
WB   = os.environ.get("WORKBOOK_PATH", os.path.join(ROOT, "MRA_Shop_Board_v6_9_7.xlsx"))
OUT  = os.path.join(ROOT, "site", "data.js")

PHYSICAL_BAYS = ["Bay 2 Front", "Bay 2 Back", "Bay 3 Front", "Bay 3 Back",
                 "Bay 4 Front", "Bay 4 Back", "Bay 5 Front", "Bay 5 Back",
                 "Parking Lot", "On Hold/Off-Site"]

def s(v):
    return "" if v is None else str(v).strip()

def iso(v):
    if isinstance(v, (datetime.datetime, datetime.date)):
        return v.strftime("%Y-%m-%d")
    return None

def mdy(v):
    if isinstance(v, (datetime.datetime, datetime.date)):
        return v.strftime("%m/%d/%y")
    return ""

def parse_tasks(text):
    """Open tasks = numbered lines; lines starting with x/X are done. Flag 'Sal' lines."""
    open_, done, sal = [], 0, 0
    if text:
        for raw in str(text).split("\n"):
            ln = raw.strip()
            if not ln:
                continue
            if re.match(r"^[xX]\s", ln):
                done += 1
            elif re.match(r"^\d+\s*[.\)\-]", ln):
                open_.append(ln)
                if re.search(r"(?i)\bsal\b", ln):
                    sal += 1
    return open_, done, sal

wb = openpyxl.load_workbook(WB, data_only=True)

# ---- Input -> bay / pipeline / leave jobs --------------------------------
jobs = []
ws = wb["Input"]
for r in range(4, ws.max_row + 1):
    proj = s(ws.cell(r, 2).value)
    if proj == "":
        continue
    bay    = s(ws.cell(r, 1).value)
    client = s(ws.cell(r, 3).value)
    job    = s(ws.cell(r, 4).value)
    status = s(ws.cell(r, 7).value)
    notes  = ws.cell(r, 8).value
    pm     = s(ws.cell(r, 11).value)
    sd = ws.cell(r, 5).value
    cd = ws.cell(r, 6).value
    open_, done, sal = parse_tasks(notes)

    category = "bay"
    if status == "Leave" or bay == "APL/Holidays":
        category = "leave"
    elif bay not in PHYSICAL_BAYS:
        category = "pipeline"

    jobs.append({
        "row": r, "bay": bay, "project": proj, "client": client, "jobNum": job,
        "status": status, "pm": pm,
        "startISO": iso(sd), "completionISO": iso(cd),
        "startText": mdy(sd), "completionText": mdy(cd),
        "category": category,
        "openTasks": open_, "openCount": len(open_), "doneCount": done, "salOpen": sal,
    })

# ---- Project Tasks -> long-term portfolio --------------------------------
projects = []
if "Project Tasks" in wb.sheetnames:
    pws = wb["Project Tasks"]
    pmap, order = {}, []
    for r in range(2, pws.max_row + 1):
        name = s(pws.cell(r, 1).value)
        if name == "":
            continue
        if name not in pmap:
            pmap[name] = {"name": name, "pm": "", "minStart": None, "maxFinish": None,
                          "taskCount": 0, "doneCount": 0, "milestones": []}
            order.append(name)
        o = pmap[name]
        o["taskCount"] += 1
        if s(pws.cell(r, 9).value) == "Completed":
            o["doneCount"] += 1
        pm = s(pws.cell(r, 10).value)
        if pm and not o["pm"]:
            o["pm"] = pm
        sd = pws.cell(r, 5).value
        fd = pws.cell(r, 6).value
        if isinstance(sd, (datetime.datetime, datetime.date)):
            if o["minStart"] is None or sd < o["minStart"]:
                o["minStart"] = sd
        if isinstance(fd, (datetime.datetime, datetime.date)):
            if o["maxFinish"] is None or fd > o["maxFinish"]:
                o["maxFinish"] = fd
        if s(pws.cell(r, 11).value) == "Yes":
            md = fd if isinstance(fd, (datetime.datetime, datetime.date)) else \
                 (sd if isinstance(sd, (datetime.datetime, datetime.date)) else None)
            if md:
                o["milestones"].append({"name": s(pws.cell(r, 4).value), "dateISO": iso(md)})
    for name in order:
        o = pmap[name]
        pct = round(o["doneCount"] * 100.0 / o["taskCount"]) if o["taskCount"] else 0
        projects.append({
            "name": o["name"], "pm": o["pm"],
            "startISO": iso(o["minStart"]), "finishISO": iso(o["maxFinish"]),
            "taskCount": o["taskCount"], "doneCount": o["doneCount"], "pct": pct,
            "milestones": o["milestones"],
        })

now = datetime.datetime.now()
payload = {
    "generatedAt": now.strftime("%Y-%m-%dT%H:%M:%S"),
    "generatedText": now.strftime("%a %b ") + str(now.day) + now.strftime(", %Y  ")
                     + now.strftime("%I:%M %p").lstrip("0"),
    "todayISO": now.strftime("%Y-%m-%d"),
    "physicalBays": PHYSICAL_BAYS,
    "jobs": jobs,
    "projects": projects,
}
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf-8") as f:
    f.write("// Auto-generated by build_data.py - do not edit by hand\n")
    f.write("window.MRA_DATA = " + json.dumps(payload, ensure_ascii=False, indent=1) + ";")

print(f"Wrote {len(jobs)} jobs and {len(projects)} projects to site/data.js")
