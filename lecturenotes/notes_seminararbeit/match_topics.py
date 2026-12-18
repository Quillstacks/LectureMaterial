#!/usr/bin/env python3
"""Match students to seminar topics from a grid filled in by hand.

The grid is matching.md next to this script. Markdown is not committed
to the public repository, so the marks stay private. Rows are topic
files in chapters/, columns are students. One mark per cell:

    *        this student gets this topic, fixed
    +        fits
    -        not this student
    (empty)  possible

    python3 match_topics.py            propose a matching, change nothing
    python3 match_topics.py --apply    write it: \\assignedto on every topic
                                       page, the topic list in
                                       notes_seminararbeit.tex

Names go onto the pages exactly as written in the grid's student list.
Every run also writes a status block at the top of matching.md: who is
fixed, who is left, which topics are left.

Every student gets exactly one topic. The proposal puts as many students
as possible on a topic marked + and never on one marked -. Topics that
nobody gets leave the PDF; parked topics that someone gets come back.
"""
import argparse
import datetime
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
CHAPTERS = HERE / "chapters"
MAIN = HERE / "notes_seminararbeit.tex"
GRID = HERE / "matching.md"

MARKS = ("*", "+", "-", "")
FORBIDDEN = 10**6
INPUT_RE = re.compile(r"^\s*(%\s*)?\\input\{chapters/([^}]+)\.tex\}\s*(?:%\s*(.*))?$")
ASSIGNED_RE = re.compile(r"\\assignedto\{([^}]*)\}")
CHAPTER_RE = re.compile(r"\\chapter\{([^}]*)\}")


def fail(msg):
    sys.exit(f"match_topics: {msg}")


# ----------------------------------------------------------------------
# Reading
# ----------------------------------------------------------------------
def read_grid(path):
    students, rows, in_students = [], [], False
    for line in path.read_text().splitlines():
        s = line.strip()
        if s.startswith("#"):
            in_students = s.lstrip("#").strip().lower().startswith("students")
            continue
        if in_students and s.startswith("- "):
            students.append(s[2:].strip())
        if s.startswith("|"):
            rows.append([c.strip() for c in s.strip().strip("|").split("|")])
    if not rows:
        fail(f"no table in {path.name}")
    header, body = rows[0], [r for r in rows[1:] if not set("".join(r)) <= set("-: ")]

    names = [resolve(label, students) for label in header[1:]]
    if len(set(names)) != len(names):
        fail("a student appears in two columns")

    topics, marks = [], []
    for r in body:
        stem = r[0].split()[0] if r[0] else ""
        if not (CHAPTERS / f"{stem}.tex").exists():
            fail(f"row '{r[0]}': no file chapters/{stem}.tex")
        cells = (r[1:] + [""] * len(names))[: len(names)]
        for name, c in zip(names, cells):
            if c not in MARKS:
                fail(f"row {stem}, column {name}: mark '{c}' is not one of * + -")
        topics.append(stem)
        marks.append(cells)
    if len(set(topics)) != len(topics):
        fail("a topic appears in two rows")
    return names, topics, marks


def resolve(label, students):
    if not students or label in students:
        return label
    hits = [n for n in students
            if label.lower() in (n.split()[0].lower(), n.split()[-1].lower())]
    if len(hits) != 1:
        fail(f"column '{label}' matches {len(hits)} names in the student list")
    return hits[0]


def read_pages():
    """Title and current \\assignedto of every topic page."""
    pages = {}
    for f in sorted(CHAPTERS.glob("*.tex")):
        if f.stem == "topic_template":
            continue
        text = f.read_text()
        title = CHAPTER_RE.search(text)
        who = ASSIGNED_RE.search(text)
        pages[f.stem] = (title.group(1) if title else f.stem,
                         who.group(1) if who else "")
    return pages


def read_pdf_topics():
    """Stems that are \\input in the main file, uncommented."""
    live = set()
    for line in MAIN.read_text().splitlines():
        m = INPUT_RE.match(line)
        if m and not m.group(1):
            live.add(m.group(2))
    return live


# ----------------------------------------------------------------------
# Solving
# ----------------------------------------------------------------------
def hungarian(cost):
    """Minimum-cost assignment of every row to a distinct column, rows <= columns."""
    n, m = len(cost), len(cost[0]) if cost else 0
    if n == 0:
        return []
    inf = float("inf")
    u, v, p, way = [0] * (n + 1), [0] * (m + 1), [0] * (m + 1), [0] * (m + 1)
    for i in range(1, n + 1):
        p[0], j0 = i, 0
        minv, used = [inf] * (m + 1), [False] * (m + 1)
        while True:
            used[j0] = True
            i0, delta, j1 = p[j0], inf, 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]:
                        minv[j], way[j] = cur, j0
                    if minv[j] < delta:
                        delta, j1 = minv[j], j
            for j in range(m + 1):
                if used[j]:
                    u[p[j]] += delta
                    v[j] -= delta
                else:
                    minv[j] -= delta
            j0 = j1
            if p[j0] == 0:
                break
        while j0:
            j1 = way[j0]
            p[j0] = p[j1]
            j0 = j1
    out = [-1] * n
    for j in range(1, m + 1):
        if p[j]:
            out[p[j] - 1] = j - 1
    return out


def solve(names, topics, marks, banned=frozenset(), live=frozenset()):
    """Return {student: topic}, number on + or *, students forced onto a -."""
    fixed = {}
    for ti, t in enumerate(topics):
        for si, s in enumerate(names):
            if marks[ti][si] == "*":
                if s in fixed:
                    fail(f"{s} has * on two topics")
                if t in fixed.values():
                    fail(f"{t} has * for two students")
                fixed[s] = t
    free_s = [s for s in names if s not in fixed]
    free_t = [t for t in topics if t not in fixed.values()]
    if len(free_s) > len(free_t):
        fail(f"{len(names)} students but only {len(topics)} topics in the grid")

    def cost(s, t):
        mark = marks[topics.index(t)][names.index(s)]
        if mark == "-" or (s, t) in banned:
            return FORBIDDEN
        # Ties go to topics already in the PDF, so filling a gap does not
        # bring a parked topic back.
        return (-1 if mark == "+" else 0) - (0.01 if t in live else 0)

    rows = [[cost(s, t) for t in free_t] for s in free_s]
    result = dict(fixed)
    for i, j in enumerate(hungarian(rows)):
        result[free_s[i]] = free_t[j]
    forced = [s for s in free_s if cost(s, result[s]) >= FORBIDDEN]
    score = sum(marks[topics.index(t)][names.index(s)] in ("+", "*")
                for s, t in result.items())
    return result, score, forced


# ----------------------------------------------------------------------
# Writing
# ----------------------------------------------------------------------
STATUS_START = "<!-- status: written by match_topics.py, do not edit -->"
STATUS_END = "<!-- /status -->"


def write_status(path, names, topics, marks, pages, live, result):
    """Put who is fixed, who is left and which topics are left at the top of the grid file."""
    fixed = {}
    for ti, t in enumerate(topics):
        for si, s in enumerate(names):
            if marks[ti][si] == "*":
                fixed[s] = t
    left = [s for s in names if s not in fixed]
    free = [t for t in topics if t not in fixed.values()]
    stamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    out = [STATUS_START, f"## Status ({stamp})", "",
           f"**Fixed, {len(fixed)} of {len(names)}:**", ""]
    for s in names:
        if s in fixed:
            out.append(f"- {s}: {pages[fixed[s]][0]} (`{fixed[s]}`)")
    out += ["", f"**Still to place:** {', '.join(left) if left else 'nobody'}"]
    for s in left:
        plus = [pages[t][0] for t in free if marks[topics.index(t)][names.index(s)] == "+"]
        if plus:
            out.append(f"- {s}: marked + on {', '.join(plus)}")
    in_pdf = [f"{pages[t][0]} (`{t}`)" for t in free if t in live]
    parked = [f"`{t}`" for t in free if t not in live]
    out += ["", "**Topics left in the PDF:** " + (", ".join(in_pdf) or "none"),
            "", "**Topics left, parked:** " + (", ".join(parked) or "none")]
    if left:
        out += ["", "**Proposal for the rest:** "
                + ", ".join(f"{s} to {pages[result[s]][0]}" for s in left)]
    out.append(STATUS_END)

    text = path.read_text()
    if STATUS_START in text and STATUS_END in text:
        head, rest = text.split(STATUS_START, 1)
        tail = rest.split(STATUS_END, 1)[1].lstrip("\n")
        text = head + "\n".join(out) + "\n\n" + tail
    else:
        cut = text.find("## Students")
        cut = cut if cut >= 0 else len(text)
        text = text[:cut] + "\n".join(out) + "\n\n" + text[cut:]
    path.write_text(text)


def apply(result, topics, pages):
    today = datetime.date.today().isoformat()
    by_topic = {t: s for s, t in result.items()}

    for stem in pages:
        if stem not in topics:
            continue
        f = CHAPTERS / f"{stem}.tex"
        who = by_topic.get(stem, "open")
        text = f.read_text()
        new = ASSIGNED_RE.sub(lambda m: f"\\assignedto{{{who}}}", text, count=1)
        if new != text:
            f.write_text(new)

    lines = MAIN.read_text().splitlines()
    idx = [i for i, l in enumerate(lines) if INPUT_RE.match(l)]
    if not idx:
        fail("no \\input{chapters/...} lines in notes_seminararbeit.tex")
    first, last = idx[0], idx[-1]
    if first > 0 and lines[first - 1].startswith("% Matched with match_topics.py"):
        first -= 1
    reasons, stems = {}, set(topics)
    for i in idx:
        m = INPUT_RE.match(lines[i])
        stems.add(m.group(2))
        if m.group(1):
            reasons[m.group(2)] = m.group(3) or ""
    block = [f"% Matched with match_topics.py on {today}. "
             "Topics without a student are commented out."]
    for stem in sorted(stems):
        if stem in by_topic:
            block.append(f"\\input{{chapters/{stem}.tex}}")
        else:
            why = reasons.get(stem) or f"no student, {today}"
            block.append(f"% \\input{{chapters/{stem}.tex}}  % {why}")
    lines[first:last + 1] = block
    MAIN.write_text("\n".join(lines) + "\n")


# ----------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--apply", action="store_true",
                    help="write the matching into the topic pages and the main file")
    ap.add_argument("--grid", type=pathlib.Path, default=GRID)
    args = ap.parse_args()

    names, topics, marks = read_grid(args.grid)
    pages = read_pages()
    live = read_pdf_topics()
    now = {}
    for stem, (_, who) in pages.items():
        if stem not in live or who in ("", "open"):
            continue
        hits = [n for n in names if who == n or who in (n.split()[0], n.split()[-1])]
        now[hits[0] if len(hits) == 1 else who] = stem

    result, score, forced = solve(names, topics, marks, live=frozenset(live))
    mark_of = lambda s, t: marks[topics.index(t)][names.index(s)] or " "

    print(f"Proposal: {score} of {len(names)} students on a topic marked + or *.\n")
    w = max(len(s) for s in names)
    for s in names:
        t = result[s]
        was = now.get(s, "no topic")
        change = "" if was == t else f"   (now: {was})"
        print(f"  {s:<{w}}  [{mark_of(s, t)}]  {t:<26} {pages[t][0]}{change}")

    if forced:
        print("\nNo allowed topic left for: " + ", ".join(forced)
              + ". They sit on a topic marked -. Free up a topic or remove a -.")
    blank = [s for s in names if mark_of(s, result[s]) == " "]
    if blank:
        print("\nOn a topic without +, picked only to fill the gap: " + ", ".join(blank) + ".")

    chosen = set(result.values())
    leave = sorted(t for t in live if t not in chosen)
    come = sorted(t for t in chosen if t not in live)
    if leave:
        print("\nLeave the PDF:  " + ", ".join(leave))
    if come:
        print("Come back into the PDF:  " + ", ".join(come))

    alts = []
    for s in names:
        if mark_of(s, result[s]) == "*":
            continue
        r2, sc2, f2 = solve(names, topics, marks, banned={(s, result[s])},
                            live=frozenset(live))
        if sc2 == score and not f2:
            moved = [f"{x} -> {r2[x]}" for x in names if x != s and r2[x] != result[x]]
            alts.append(f"  {s} -> {r2[s]}" + (f"  (then {', '.join(moved)})" if moved else ""))
    if alts:
        print("\nEqually good alternatives, one change each. Mark * to settle them:")
        print("\n".join(alts))

    write_status(args.grid, names, topics, marks, pages, live, result)

    if args.apply:
        if forced:
            fail("not written: someone would get a topic marked -")
        apply(result, topics, pages)
        print("\nWritten. Rebuild with: latexmk -pdf notes_seminararbeit.tex")
    else:
        print("\nNothing written. Run with --apply to write it.")


if __name__ == "__main__":
    main()
