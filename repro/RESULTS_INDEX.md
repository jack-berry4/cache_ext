# Results index

Generated from `results/*.json`. Sizes are cgroup `memory.max`.

| File | Benchmark(s) | Sizes (GiB) | Policies | Runs |
|---|---|---|---|---|
| filesearch_results.json | filesearch | 1.0 | baseline_test, cache_ext_test | 6 |
| filesearch_results_mglru.json | filesearch | 1.0 | baseline_test | 3 |
| filesearch_sweep.json | filesearch | 0.25, 0.5, 1.0, 1.5, 2.0 | baseline_test, cache_ext_test | 30 |
| filesearch_sweep2.json | filesearch | 0.75, 1.25, 1.4 | baseline_test, cache_ext_test | 18 |
| filesearch_sweep2_mglru.json | filesearch | 0.75, 1.25, 1.4 | baseline_test | 9 |
| filesearch_sweep3.json | filesearch | 0.25, 0.5, 0.75, 1.0, 1.25, 1.4, 1.5, 2.0 | baseline_test, cache_ext_test | 48 |
| filesearch_sweep3_mglru.json | filesearch | 0.25, 0.5, 0.75, 1.0, 1.25, 1.4, 1.5, 2.0 | baseline_test | 24 |
| filesearch_sweep_mglru.json | filesearch | 0.25, 0.5, 1.0, 1.5, 2.0 | baseline_test | 15 |
| get_scan_short.json | mixed_get_scan | 10.0 | baseline_test, get_scan | 15 |
| get_scan_short_mglru.json | mixed_get_scan | 10.0 | baseline_test | 3 |
| twitter_pct_52_results.json | twitter_cluster52_bench | 0.0 | baseline_test, lhd | 8 |
| twitter_same_18_results.json | twitter_cluster18_bench | 0.0 | baseline_test, lhd, sampling | 9 |
| twitter_same_18_results_mglru.json | twitter_cluster18_bench | 0.0 | baseline_test | 3 |
| twitter_same_24_results.json | twitter_cluster24_bench | 0.0 | baseline_test, lhd, sampling | 9 |
| twitter_same_24_results_mglru.json | twitter_cluster24_bench | 0.0 | baseline_test | 3 |
| twitter_short_17_results.json | twitter_cluster17_bench | 0.0 | baseline_test, lhd, s3fifo, sampling | 21 |
| twitter_short_17_results_mglru.json | twitter_cluster17_bench | 0.0 | baseline_test | 6 |
| twitter_short_18_results.json | twitter_cluster18_bench | 0.0 | baseline_test, lhd, s3fifo, sampling | 12 |
| twitter_short_18_results_mglru.json | twitter_cluster18_bench | 0.0 | baseline_test | 3 |
| twitter_short_24_results.json | twitter_cluster24_bench | 0.0 | baseline_test, lhd, s3fifo, sampling | 12 |
| twitter_short_24_results_mglru.json | twitter_cluster24_bench | 0.0 | baseline_test | 3 |
| twitter_short_34_results.json | twitter_cluster34_bench | 0.0 | baseline_test, lhd, s3fifo, sampling | 21 |
| twitter_short_34_results_mglru.json | twitter_cluster34_bench | 0.0 | baseline_test | 6 |
| twitter_short_52_results.json | twitter_cluster52_bench | 0.0 | baseline_test, lhd, s3fifo, sampling | 21 |
| twitter_short_52_results_mglru.json | twitter_cluster52_bench | 0.0 | baseline_test | 6 |
| twitter_trial_24_results.json | twitter_cluster24_bench | 0.0 | baseline_test, lhd | 2 |
| twitter_trial_24_results_mglru.json | twitter_cluster24_bench | 0.0 | baseline_test | 1 |
| ycsb_rerun.json | ycsb_c | 5.0, 20.0 | baseline_test, lhd, sampling | 12 |
| ycsb_short.json | uniform, ycsb_a, ycsb_b, ycsb_c, ycsb_f | 10.0 | baseline_test, fifo, lhd, mglru, mru, s3fifo, sampling | 70 |
| ycsb_short_mglru.json | uniform, ycsb_a, ycsb_b, ycsb_c, ycsb_f | 10.0 | baseline_test | 10 |
| ycsb_sweep.json | ycsb_c | 2.5, 5.0, 20.0 | baseline_test, lhd, sampling | 18 |
| ycsb_sweep_mglru.json | ycsb_c | 2.5, 5.0, 20.0 | baseline_test | 6 |
