"""Generate both README figures directly from the DP and reference grid."""
import csv
from pathlib import Path
import sys

here = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(here / "src"))
from recursive_ai import Project, solve, schedule

out = here / "docs"
out.mkdir(exist_ok=True)
p = Project()
r = solve(p)
items = []


def rect(x, y, w, h, color, corner=0):
    items.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{corner}" fill="{color}"/>')


def label(x, y, text, size=18, color="#e9edff", weight=400, anchor="start"):
    items.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                 f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')


def save(name, title, height):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 {height}" role="img">'
           f'<title>{title}</title><g font-family="Inter,Segoe UI,Arial,sans-serif">\n'
           + "\n".join(items) + "</g></svg>\n")
    (out / name).write_text(svg, encoding="utf-8", newline="\n")
    items.clear()


rect(0, 0, 1120, 469, "#122248", 22)
label(43, 47, "RECURSIVE AI DEVELOPMENT     /     192 SLOTS     /     SYNTHETIC CASE", 15, "#aebffb", 650)
label(43, 102, "Two paths to the same maximum", 39, "#ffffff", 650)
label(43, 139, "An extra adoption saves two compute units but delays the last release by four slots.", 21)
for x, color, name in [(45, "#8ca7ff", "Work + setup"), (243, "#ffcd79", "Science during waits"),
                       (511, "#50dac1", "Science after final release")]:
    rect(x, 176, 15, 15, color, 3)
    label(x+24, 190, name, 17)
label(1075, 190, "OUTPUT", 15, "#aebffb", 600, "end")
for i, (name, opt, idx) in enumerate([("B", r.B, 0), ("One", r.One, 0), ("R · 2 adoptions", r.R, 0),
                                       ("R · 3 adoptions", r.R, 1)]):
    y = 218 + i*51
    label(45, y+23, name, 19, "#ffffff", 600)
    for s in schedule(p, opt.plans[idx]):
        color = "#8ca7ff" if s.activity != "science" else "#50dac1" if s.context == "tail" else "#ffcd79"
        rect(211+4*s.start, y, 4*(s.end-s.start), 31, color)
        if s.context == "tail":
            label(211+2*(s.start+s.end), y+22, f"{s.end-s.start} final slots", 17, "#0b3744", 600, "middle")
    label(1075, y+23, f"{int(opt.value):,}", 21, "#ffffff", 600, "end")
for tick in range(0, 193, 32):
    label(211+4*tick, 440, str(tick), 16, "#b8c9f9", 400, "middle")
label(45, 440, "Elapsed slots", 16, "#b8c9f9")
save("calendar.svg", "Output by deadline under B, One and two recursive plans", 469)

with (here / "results/settings.csv").open() as f:
    grid = [x for x in csv.DictReader(f) if int(x["eta2"]) > 0]
n = len(grid)
equal = sum(x["R"] == x["B"] for x in grid)
multi = sum(int(x["R"]) > int(x["One"]) for x in grid)
rect(0, 0, 1120, 247, "#f2f5fc", 20)
label(42, 53, f"When does recursion add output?   /   {n:,} positive-transfer settings", 26, "#132444", 650)
x = 42
for count, name, color in [(equal, "Tie with B", "#a8bad9"),
                           (n-equal-multi, "One adoption suffices for a gain", "#354fee"),
                           (multi, "Multiple adoptions needed", "#107b74")]:
    width = count * 1036 / n
    rect(round(x, 4), 88, round(width-2, 4), 46, color)
    label(x+width/2, 119, f"{count:,}", 22, "#102545" if count == equal else "white", 650, "middle")
    x += width
for i, (name, color) in enumerate([("Tie with B", "#a8bad9"), ("Gain with one adoption sufficient", "#354fee"),
                                    ("Gain needs repeated adoption", "#107b74")]):
    x = (42, 295, 734)[i]
    rect(x, 161, 15, 15, color, 3)
    label(x+24, 175, name, 18, "#132444", 530)
label(42, 219, "Each synthetic input combination has equal weight. Counts do not estimate real-world probabilities.", 17, "#50607c")
save("grid.svg", "Breakdown of the synthetic settings with positive transfer", 247)
