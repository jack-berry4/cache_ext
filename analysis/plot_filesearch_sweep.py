#!/usr/bin/env python3
"""Plot file search runtime vs. cgroup memory limit (E4) from one session.

Usage: python3 analysis/plot_filesearch_sweep.py results/filesearch_sweep3.json [out.png]
Reads the matching *_mglru.json from the same session if it exists.
"""
import collections, json, os, statistics as st, sys
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

src = sys.argv[1]; out = sys.argv[2] if len(sys.argv) > 2 else "filesearch_sweep.png"
series = collections.defaultdict(lambda: collections.defaultdict(list))
for f, base_label in ((src, "Linux default"), (src.replace(".json", "_mglru.json"), "MGLRU")):
    if not os.path.exists(f):
        continue
    for e in json.load(open(f)):
        c, r = e["config"], e["results"]
        lab = base_label if c.get("cgroup_name") == "baseline_test" else "MRU (cache_ext)"
        series[lab][c["cgroup_size"] / 2**30].append(r["runtime_sec"])

styles = {"MRU (cache_ext)": ("#257de0", "o"), "Linux default": ("#f47230", "s"), "MGLRU": ("#00b894", "^")}
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
for lab, (col, mk) in styles.items():
    if lab not in series:
        continue
    xs = sorted(series[lab]); runs = [series[lab][x] for x in xs]; m = [st.mean(r) for r in runs]
    ax.errorbar(xs, m, yerr=[[a - min(r) for a, r in zip(m, runs)], [max(r) - a for a, r in zip(m, runs)]],
                color=col, marker=mk, lw=2, capsize=3, label=lab, markeredgecolor="white")
ax.set_xlabel("Cgroup memory limit (GiB)"); ax.set_ylabel("Runtime, 10 passes (s)")
ax.set_ylim(bottom=0); ax.grid(axis="y", color="#e6e6e6"); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(frameon=False); ax.set_title("File search runtime vs. cache size (one session; whiskers min–max)", loc="left", fontsize=10)
fig.tight_layout(); fig.savefig(out); print("wrote", out)
