#!/usr/bin/env python3
"""Check a 168 week plan and turn it into a calendar (.ics) file.

  python3 make_calendar.py plan.json --check      only check the plan
  python3 make_calendar.py plan.json [-o out.ics] check it, then write the file

Reads the plan described in SKILL.md, or a file downloaded from the 168 app.
Needs only Python 3. Makes no internet connections.
"""
import argparse, hashlib, json, re, sys
from datetime import date, datetime, timedelta, timezone

DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEK = 7 * 24 * 60


def fail(message):
    sys.exit("Can't read the plan: " + message)


def length(minutes):
    h, m = divmod(minutes, 60)
    return " ".join(p for p in (f"{h} h" if h else "", f"{m} min" if m else "") if p) or "0 h"


def clock(minutes):
    minutes %= 1440
    h, m = divmod(minutes, 60)
    return f"{h % 12 or 12}{f':{m:02d}' if m else ''} {'AM' if h < 12 else 'PM'}"


def to_minutes(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 168:
        fail(f"{label} needs hours between 0 and 168.")
    return round(value * 60)


def to_day(value, label):
    if isinstance(value, int) and not isinstance(value, bool) and 0 <= value <= 6:
        return value  # the 168 app counts days from 0 (Monday)
    short = str(value).strip()[:3].title()
    if short not in DAYS:
        fail(f"{label} has a day I don't know: {value!r}.")
    return DAYS.index(short)


def load(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        fail(str(e))
    if not isinstance(data, dict):
        fail("the file should hold one plan.")
    try:
        week = date.fromisoformat(str(data.get("week")))
    except ValueError:
        fail('"week" should be a date like 2026-12-21.')
    first, hour = data.get("firstDay") or 0, data.get("dayStart") or 0
    if first not in range(7) or hour not in range(24):
        fail('"firstDay" should be 0 (Monday) to 6 (Sunday), and "dayStart" an hour from 0 to 23.')
    if week.weekday() != first:
        starts = week - timedelta(days=(week.weekday() - first) % 7)
        fail(f'"week" should be a {DAYS[first]}. {week} is a {week:%A}; that week starts {starts}.')
    names, budget = {}, {}
    for item in data.get("budget") or []:
        name = str(item.get("name", "")).strip()
        if not name:
            fail("a budget item has no name.")
        if name in budget:
            fail(f"{name} is in the budget twice.")
        budget[name] = to_minutes(item.get("hours"), name)
        names[item.get("id", name)] = name
    blocks = []
    for item in data.get("blocks") or []:
        raw = item.get("name") or names.get(item.get("activity"))
        if not raw:
            fail("a block doesn't match any activity in the budget.")
        name = str(raw).strip()
        start = re.fullmatch(r"([01]?\d|2[0-3]):([0-5]\d)", str(item.get("start")))
        if not start:
            fail(f"{name} needs a 24-hour start time like 09:00.")
        minutes = to_minutes(item.get("hours"), name)
        if minutes > 1440:
            fail(f"a {name} block is longer than a day.")
        days = sorted({to_day(d, name) for d in item.get("days") or []})
        if not days:
            fail(f"a {name} block has no days.")
        for day in days:
            # Times before dayStart belong to the night of that day, so they fall on the next date.
            at = (int(start[1]) * 60 + int(start[2]) - hour * 60) % 1440 + hour * 60
            blocks.append(((day - first) % 7 * 1440 + at, minutes, name))
    return week, budget, sorted(blocks), first


def check(budget, blocks, first_day=0):
    problems, notes = [], []
    total = sum(budget.values())
    if total > WEEK:
        problems.append(f"The budget is {length(total - WEEK)} over the 168 hours in a week.")
    placed = {}
    for _, minutes, name in blocks:
        placed[name] = placed.get(name, 0) + minutes
    for name, minutes in placed.items():
        if name not in budget:
            problems.append(f"{name} is placed but isn't in the budget.")
        elif minutes > budget[name]:
            problems.append(f"{name} has {length(minutes - budget[name])} more placed than budgeted.")
    for name, minutes in budget.items():
        if placed.get(name, 0) < minutes:
            notes.append(f"{name} still has {length(minutes - placed.get(name, 0))} to place.")
    # Compare every pair, also against the same block a week later (Sunday night into Monday).
    for i, (a, la, na) in enumerate(blocks):
        for b, lb, nb in blocks[i + 1:]:
            for shift in (0, WEEK):
                first, second = ((a, la, na), (b, lb, nb)) if not shift else ((b, lb, nb), (a + WEEK, la, na))
                shared = min(first[0] + first[1], second[0] + second[1]) - second[0]
                if shared > 0:
                    at = second[0]
                    problems.append(f"{first[2]} and {second[2]} overlap on {DAYS[(first_day + at // 1440) % 7]} at {clock(at)} for {length(shared)}.")
    return problems, notes, total, sum(placed.values())


def escape(text):
    return text.replace("\\", "\\\\").replace("\n", "\\n").replace(";", "\;").replace(",", "\\,")


def fold(line):
    """Calendar files limit a line to 75 bytes; longer ones continue after a space."""
    out, size = "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        if size + n > 74:
            out, size = out + "\r\n ", 1
        out, size = out + ch, size + n
    return out


def calendar(week, blocks):
    made = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//168//Time Budget//EN", "CALSCALE:GREGORIAN"]
    begins = datetime(week.year, week.month, week.day)
    for start, minutes, name in blocks:
        begin = begins + timedelta(minutes=start)
        uid = hashlib.sha256(f"{week}|{name}|{start}".encode()).hexdigest()[:20]
        lines += ["BEGIN:VEVENT", f"UID:{uid}@168", f"DTSTAMP:{made}", f"DTSTART:{begin:%Y%m%dT%H%M%S}",
                  f"DTEND:{begin + timedelta(minutes=minutes):%Y%m%dT%H%M%S}", f"SUMMARY:{escape(name)}",
                  "DESCRIPTION:Planned with 168", "END:VEVENT"]
    return "\r\n".join(fold(x) for x in lines + ["END:VCALENDAR"]) + "\r\n"


def main():
    ap = argparse.ArgumentParser(description="Check a 168 week plan and make a calendar file.")
    ap.add_argument("plan")
    ap.add_argument("-o", "--output", help="name of the calendar file")
    ap.add_argument("--check", action="store_true", help="only check, don't write a file")
    args = ap.parse_args()
    week, budget, blocks, first = load(args.plan)
    problems, notes, total, placed = check(budget, blocks, first)
    print(f"Week of {week}: {length(total)} budgeted, {length(placed)} placed, {length(max(0, WEEK - total))} open.")
    for n in notes:
        print("Note: " + n)
    for p in problems:
        print("Problem: " + p)
    if problems:
        sys.exit(1)
    if args.check:
        print("No overlaps." if notes else "No overlaps. The plan adds up.")
        return
    if not blocks:
        sys.exit("Nothing to write: no time blocks are placed yet.")
    out = args.output or f"168-time-blocks-{week}.ics"
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write(calendar(week, blocks))
    print(f"Wrote {out} with {len(blocks)} events.")


if __name__ == "__main__":
    main()
