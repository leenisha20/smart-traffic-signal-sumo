import glob, json
ORDER = ["light", "heavy", "uneven"]
rows = [json.load(open(f)) for f in glob.glob("results/metrics/*.json")]
rows.sort(key=lambda d: (ORDER.index(d["scenario"]), d["controller"]))
out = ["| Scenario | Controller | Avg wait (s) | Longest wait (s) | Avg wait N-S (s) | Avg wait E-W (s) | Avg queue | Max queue | Completed |",
       "|---|---|---|---|---|---|---|---|---|"]
for d in rows:
    m, s = d["mean"], d["std"]
    out.append(f"| {d['scenario']} | {d['controller']} | {m['avg_wait']:.1f} ± {s['avg_wait']:.1f} | {m['max_wait']:.0f} | "
               f"{m['avg_wait_NS']:.1f} | {m['avg_wait_EW']:.1f} | {m['avg_queue']:.1f} | {m['max_queue']:.0f} | {m['completed']:.0f} |")
text = "\n".join(out)
open("results/summary.md", "w").write(f"Mean over {rows[0]['seeds']} random seeds (± is the standard deviation across seeds).\n\n{text}\n")
print(text)
