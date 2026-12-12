# Reproducing cache_ext on a lab desktop

**Ella Drobenyuk and Jack Berry · EECS 251 Advanced Operating Systems, UC Merced · Fall 2026**

This branch is a fork of the [cache_ext artifact](https://github.com/cache-ext/cache_ext) (Zussman et al., *cache_ext: Customizing the Page Cache with eBPF*, SOSP 2025). It adds the scripts, kernel-build fix and raw results from our reproduction. **The eviction policies, the cache_ext kernel and the original benchmarks are the authors' work.** We wrote no new policies.

Everything we added is in this README and the files listed under [What's ours](#whats-ours). `git diff upstream/main --stat` shows the exact list.

## Summary of findings

| Experiment | Paper | Ours (ratio to Linux default, same session) |
|---|---|---|
| File search, 1 GiB | MRU ~2× | MRU 1.54–1.75× |
| E1 Twitter traces, 10% memory | winner varies by cluster | winner varies; 4 of 5 clusters match the paper's winner |
| E2 YCSB on LevelDB, 10 GiB | LFU best (except D), up to +37% | LFU best on A, B, C, F and uniform (1.14–1.47×); MRU worst |
| E3 GET/SCAN mix | GET-SCAN +70% GET throughput, −57% P99 | +4%, −12%; same ranking |
| **E4 cache size (new)** | one size per experiment | file search: MRU's gain goes from 1.07× (0.25 GiB) to 3.34× (1.4 GiB), then disappears once the data fits. YCSB-C: LFU leads from 5 to 20 GiB, and the gain peaks at 5–10 GiB |

The full write-up is in our final report.

## Hardware and run settings

| | Paper | Ours |
|---|---|---|
| CPU | 16-core AMD EPYC | 8-core AMD Ryzen 7 9700X (SMT off during runs) |
| Memory | 128 GB | 64 GB |
| Disk | 480 GB SSD | 500 GB NVMe SSD |
| OS / kernel | Ubuntu, cache_ext Linux 6.6.8 | Ubuntu 22.04, cache_ext Linux 6.6.8 (rebuilt as described below) |
| Run length | 45 s warmup + 240 s | 30 s warmup + 120 s (`*_short.py`) |
| Repetitions | not reported | 2–3 per configuration |

## Kernel build fix: the verifier rejected every policy

**Symptom.** Every policy failed to load, and the verifier printed a self-contradicting error:
```
R1 is of type path but path is expected
```

**Cause.** The kernel's BTF (the type catalog the verifier checks against) contained **43 copies of `struct path`**. The policy referenced one copy and the kernel hook expected another, so their type IDs didn't match. `install_kernel.sh` starts from the host's existing kernel config. On Ubuntu that config uses **DWARF 5** debug info, and Ubuntu's **pahole 1.25** (the tool that turns DWARF into BTF and merges duplicate types) deduplicated it poorly.

**Fix.**
1. Build with DWARF 4 instead of DWARF 5. This took the count from 43 to 3:
   ```bash
   cd linux
   scripts/config --disable DEBUG_INFO_DWARF5 --enable DEBUG_INFO_DWARF4
   make olddefconfig
   ```
2. Build pahole 1.28 from source (the `dwarves` project), put it first on `PATH`, then rebuild and reinstall the kernel.
3. Check the count, then load any policy:
   ```bash
   bpftool btf dump file /sys/kernel/btf/vmlinux | grep -c "STRUCT 'path'"
   ```

After this fix, all seven policies loaded. No policy code was changed. The authors' build may work on their machines because of a different host config or pahole version, but the repository doesn't document that dependency.

## Measuring fairly: compare within one session

Absolute performance on our machine drifted between days. For example, Linux default on Twitter cluster 17 measured about 320k ops/s in one session and 192k in another, and every policy slowed down together. The drive was 93% full at the time, and the kernel logged NVMe requests stalling for over 30 s.

**Rule:** only compare policies that ran back to back in one batch, each divided by Linux default from the same batch. Mixing days misled us twice:
- LHD on Twitter cluster 34 looked like 1.1–2.0× across days. In one session it was +15% (the paper reports +13%).
- LHD appeared to beat LFU on YCSB at 20 GiB. In one session, LFU led.

`analysis/summarize.py` follows this rule. Each results file is one session, and `X_mglru.json` holds the MGLRU baseline runs from the same session as `X.json`.

## What's ours

| Path | What it does |
|---|---|
| `bench/*_short.py` | The authors' benchmarks with shorter runs (30 s warmup, 120 s measured) for our hardware |
| `bench/bench_filesearch_sweep*.py` | **E4:** file search at several cgroup memory limits (0.25–2 GiB) |
| `bench/bench_leveldb_sweep*.py`, `bench_leveldb_5g.py` | **E4:** YCSB-C at 2.5, 5, 10 and 20 GiB |
| `bench/bench_twitter_trace_pct.py` | Twitter traces at other memory percentages (only partly run) |
| `bench/*_trial.py`, `eval/*/run_trial.sh` | Quick pipeline checks before full runs |
| `eval/*/run_*.sh` (except the authors' `run.sh`) | Per-experiment run scripts: which policies, sizes and repetitions |
| `repro/orchestration/run_all*.sh` | Batch runners: run steps in order, log START/OK/FAIL to a status file, restore SMT/swap/MGLRU after each step, skip finished configs on rerun |
| `analysis/summarize.py` | Results JSON → same-session ratios to default with min–max range and P99 change (optional CSV) |
| `analysis/plot_filesearch_sweep.py` | E4 file search figure |
| `results/*.json` | Raw results (format below) |
| `repro/logs/` | Batch status files and the saved kernel log from the Dec 7 crash |
| `repro/RESULTS_INDEX.md` | Generated list of each results file with its benchmarks, sizes, policies and run counts |

`My-YCSB` is a submodule. For E3 we used the authors' `leveldb-scan` branch, as their GET/SCAN instructions describe.

## Results format

Each `results/*.json` file is a list of runs:
```json
{"config":  {"benchmark": "ycsb_c", "cgroup_size": 5368709120, "cgroup_name": "cache_ext_test",
             "policy_loader": ".../cache_ext_sampling.out", "iteration": 1,
             "runtime_seconds": 120, "warmup_runtime_seconds": 30, "cpus": 8},
 "results": {"throughput_avg": 15410.22, "latency_p99": 7643931.39, "...": "..."}}
```
- `cgroup_name: baseline_test` means no cache_ext policy (Linux default, or MGLRU when the file name ends in `_mglru`).
- `cache_ext_sampling` is the authors' LFU (it samples pages and evicts the least-used ones).
- Throughput is in ops/s. Latencies are in nanoseconds. File search reports `runtime_sec` for 10 ripgrep passes.
- File search runs record no `policy_loader`. The `cache_ext_test` runs there use MRU.

To summarize all results:
```bash
python3 analysis/summarize.py results --csv summary.csv
python3 analysis/plot_filesearch_sweep.py results/filesearch_sweep3.json
```

## Reproducing

1. Follow the authors' README to build and install the cache_ext kernel, applying the BTF fix above. Boot it with `sudo grub-reboot` so the stock kernel stays the default.
2. Download the authors' prepared datasets: the LevelDB YCSB database (~109 GB) and the Twitter cluster databases. A full database working copy is made before each run, so plan for about twice the dataset size in free disk space.
3. Run one experiment, e.g. `bash eval/ycsb/run_short.sh`, or a batch with `repro/orchestration/run_all4.sh`. Paths in these scripts assume the repo is at `~/cx/cache_ext`; edit them for your layout.
4. Recommended: `sudo sysctl -w kernel.panic=10 kernel.softlockup_panic=1 kernel.hardlockup_panic=1`, so a hang reboots the machine instead of stalling it. Never interrupt a run while a policy is loading; that crashed our kernel once.

## Known issues and limitations

- **Two kernel instabilities**, observed but not diagnosed:
  - A freeze during S3-FIFO on Twitter cluster 24 (~70 MiB cgroup). Nothing was logged, and the same runs later completed.
  - A crash after one run was interrupted while another was loading a policy. The kernel logged repeated `BUG: Bad rss-counter state` messages and rebooted. The log is in `repro/logs/`.
- 2–3 runs per configuration. P99 was affected by disk stalls.
- Not run: the paper's isolation and overhead experiments, the full Twitter 5%/20% runs, and the longer, lower-memory GET/SCAN runs.

## Citation

```
T. Zussman, I. Zarkadas, J. Carin, A. Cheng, H. Franke, J. Pfefferle, A. Cidon.
cache_ext: Customizing the Page Cache with eBPF. SOSP 2025.
```
