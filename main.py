from pathlib import Path

from exporters import to_excel, to_pdf
from timetable import TimetableGenerator

gen = TimetableGenerator(seed=42)
results = gen.generate(options=3)
if not results:
    raise SystemExit("No valid timetable found. Relax constraints in data/config.json.")

best = results[0]
for group in gen.data["groups"]:
    print(f"\n=== {group} ===")
    print(gen.grid(best, group).map(lambda v: v.split(" | ")[0]).to_string())
print("\nMetrics:", gen.metrics(best))
print("Conflicts:", gen.conflicts(best) or "none")

out = Path("output")
out.mkdir(exist_ok=True)
(out / "timetable.xlsx").write_bytes(to_excel(gen, best))
(out / "timetable.pdf").write_bytes(to_pdf(gen, best))
print("Saved Excel and PDF files in output/")
