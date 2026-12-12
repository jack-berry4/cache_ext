#!/usr/bin/env python3
"""Summarize cache_ext benchmark results as same-session ratios to Linux default.

Usage:  python3 analysis/summarize.py [results_dir] [--csv out.csv]

Each results file is one session. A file named X_mglru.json holds the MGLRU
baseline runs from the same session as X.json, so the two are grouped together.
Ratios are always relative to the Linux-default runs in that same group, never
to default runs from another file (see README: "Measuring fairly").
"""
import argparse, collections, csv, glob, json, os, statistics as st, sys

POLICY_NAMES = {"sampling": "LFU", "lhd": "LHD", "s3fifo": "S3-FIFO", "fifo": "FIFO",
                "mru": "MRU", "mglru": "MGLRU (cache_ext)", "get_scan": "GET-SCAN"}
METRICS = ["runtime_sec", "throughput_avg", "read_throughput_avg"]  # first one present wins


def policy_of(cfg, fname):
    loader = cfg.get("policy_loader")
    if loader:
        stem = os.path.basename(loader).removeprefix("cache_ext_").removesuffix(".out")
        return POLICY_NAMES.get(stem, stem)
    if cfg.get("cgroup_name") == "baseline_test":
        return "MGLRU" if "_mglru" in fname else "default"
    if "filesearch" in fname:
        return "MRU"  # the file search benchmarks load MRU without recording a loader
    return cfg.get("cgroup_name", "?")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir", nargs="?", default="results")
    ap.add_argument("--csv")
    a = ap.parse_args()

    groups = collections.defaultdict(lambda: collections.defaultdict(list))
    for f in sorted(glob.glob(os.path.join(a.results_dir, "*.json"))):
        name = os.path.basename(f)
        session = name.replace("_mglru", "").removesuffix(".json")
        try:
            data = json.load(open(f))
        except Exception as e:
            print(f"skip {name}: {e}", file=sys.stderr); continue
        for e in data if isinstance(data, list) else [data]:
            c, r = e.get("config", {}), e.get("results", {})
            metric = next((m for m in METRICS if r.get(m)), None)
            if not metric:
                continue
            key = (session, c.get("benchmark", "?"), round(c.get("cgroup_size", 0) / 2**30, 3), metric)
            groups[key][policy_of(c, name)].append((r[metric], r.get("latency_p99")))

    rows = []
    for (session, bench, gib, metric), pols in sorted(groups.items()):
        base = pols.get("default")
        bm = st.mean(v for v, _ in base) if base else None
        bp = st.mean(p for _, p in base if p) if base and all(p for _, p in base) else None
        lower_better = metric == "runtime_sec"
        for pol, runs in sorted(pols.items(), key=lambda kv: kv[0] != "default"):
            vals = [v for v, _ in runs]
            row = {"session": session, "benchmark": bench, "cgroup_GiB": gib, "policy": pol,
                   "metric": metric, "n": len(vals), "mean": round(st.mean(vals), 3)}
            if bm:
                f = (lambda v: bm / v) if lower_better else (lambda v: v / bm)
                row["vs_default"] = round(f(st.mean(vals)), 3)
                row["vs_default_min"] = round(min(map(f, vals)), 3)
                row["vs_default_max"] = round(max(map(f, vals)), 3)
            p99 = [p for _, p in runs if p]
            if bp and len(p99) == len(runs):
                row["p99_change"] = f"{st.mean(p99) / bp - 1:+.0%}"
            rows.append(row)

    cols = ["session", "benchmark", "cgroup_GiB", "policy", "metric", "n", "mean",
            "vs_default", "vs_default_min", "vs_default_max", "p99_change"]
    if a.csv:
        with open(a.csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, cols); w.writeheader(); w.writerows(rows)
    last = None
    for r in rows:
        k = (r["session"], r["benchmark"], r["cgroup_GiB"])
        if k != last:
            print(f"\n{r['session']}  {r['benchmark']}  {r['cgroup_GiB']} GiB  ({r['metric']})")
            last = k
        rng = f" [{r['vs_default_min']}-{r['vs_default_max']}]" if "vs_default" in r else ""
        print(f"  {r['policy']:<18} n={r['n']}  mean={r['mean']:<12} "
              f"{'x'+str(r.get('vs_default','-')):<8}{rng}  {r.get('p99_change','')}")


if __name__ == "__main__":
    main()
