# GOLD rounds — codex gpt-6.2-astra

_Generated 2026-12-01 19:55Z by `scripts/gold_rounds_report.py`; do not hand-edit._
Rounds recorded: 5. The aggregate is in [BENCHMARK.md](../../../BENCHMARK.md) (GOLD section).

Run dates: 2026-11-30 – 2026-12-01 UTC. codex-cli 0.172.0, model gpt-6.2-astra.

Total tokens = fresh input + cache read + output (+ reasoning only where a client
reports it separately; Codex output already includes reasoning). Agent time excludes
setup, validation and judging. Unscored long-run turns are excluded from every sum.
Eff. score is the mean harness efficiency score (0-100, compute_efficiency_score:
exponential decay of agent time and cost); it is diagnostic and absolute.
Missing evidence is UNKNOWN, never zero.

## Per round

| Round | One-shots passed | Sequence turns passed | Unscored turns | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 11/13 | 28/28 | 2 | 1.65M | 107.73M | 310.7K | 77.5K | 109.69M | $68.68 | 298.2m | 9.4 |
| r2 | 11/13 | 27/28 | 2 | 1.50M | 110.98M | 329.7K | 83.7K | 112.81M | $69.61 | 227.9m | 10.0 |
| r3 | 11/13 | 27/28 | 2 | 1.42M | 110.45M | 317.8K | 76.5K | 112.19M | $68.29 | 202.8m | 9.5 |
| r4 | 12/13 | 27/28 | 2 | 2.00M | 130.80M | 386.0K | 121.7K | 133.19M | $83.78 | 307.9m | 8.0 |
| r5 | 11/13 | 27/28 | 2 | 1.47M | 104.23M | 308.3K | 75.0K | 106.00M | $65.76 | 221.7m | 9.1 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 5/5 rounds | 9.00M | $5.35 | 19.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 7.84M | $4.50 | 23.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 603.3K | $0.63 | 3.0m | 3.6 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 9.07M | $6.11 | 25.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 3/5 rounds | 15.00M | $8.86 | 25.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 7.39M | $4.87 | 17.1m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 3/5 rounds | 12.66M | $7.54 | 21.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 2.58M | $2.11 | 8.7m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 1.27M | $1.15 | 4.2m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 2.56M | $1.92 | 6.3m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 3.28M | $2.41 | 9.2m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 2.08M | $1.62 | 5.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 1.93M | $1.65 | 5.6m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 70/70 turns | 35.17M | $18.21 | 47.4m | 1.4 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 66/70 turns | 3.18M | $2.19 | 8.5m | 25.2 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 114.3K | 8.87M | 21.6K | 5.7K | 9.00M | $5.33 | 19.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 74.7K | 6.38M | 18.7K | 4.3K | 6.48M | $3.90 | 21.9m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 25.4K | 605.1K | 5.0K | 646 | 635.4K | $0.64 | 13.4m | 2.0 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 134.3K | 9.07M | 42.3K | 21.1K | 9.24M | $6.39 | 30.0m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 180.2K | 16.17M | 42.4K | 14.4K | 16.39M | $9.60 | 60.3m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 99.1K | 5.49M | 20.7K | 6.0K | 5.61M | $3.82 | 16.5m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 154.4K | 8.88M | 29.6K | 6.3K | 9.07M | $5.98 | 18.3m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 71.3K | 2.05M | 13.9K | 1.2K | 2.14M | $1.95 | 7.6m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 33.0K | 1.32M | 8.3K | 647 | 1.36M | $1.12 | 5.9m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 46.5K | 2.81M | 12.3K | 2.1K | 2.87M | $1.99 | 9.1m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 48.4K | 2.79M | 13.3K | 1.3K | 2.85M | $2.04 | 9.5m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 56.8K | 2.02M | 8.9K | 811 | 2.08M | $1.62 | 5.9m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 49.4K | 1.71M | 9.6K | 824 | 1.77M | $1.46 | 5.6m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 483.0K | 36.84M | 52.1K | 11.2K | 37.37M | $20.68 | 57.4m | 1.7 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 74.7K | 2.73M | 11.9K | 908 | 2.82M | $2.16 | 16.7m | 25.5 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 24.6K | 780.9K | 4.8K | 941 | 810.3K | $0.70 | 5.6m | 1.5 |
| 2 | PASS | 15.7K | 1.42M | 3.1K | 126 | 1.44M | $0.82 | 7.1m | 0.8 |
| 3 | PASS | 6.7K | 658.7K | 1.7K | 344 | 667.0K | $0.38 | 2.1m | 7.3 |
| 4 | PASS | 21.9K | 1.60M | 3.9K | 826 | 1.63M | $0.97 | 3.2m | 0.4 |
| 5 | PASS | 9.8K | 1.49M | 2.7K | 661 | 1.51M | $0.78 | 2.6m | 1.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 53.4K | 7.37M | 10.6K | 2.3K | 7.44M | $3.80 | 11.4m | 0.0 |
| 8 | PASS | 13.0K | 2.18M | 2.5K | 602 | 2.20M | $1.08 | 2.2m | 0.2 |
| 9 | PASS | 19.7K | 5.50M | 7.2K | 2.3K | 5.53M | $2.64 | 7.5m | 0.0 |
| 10 | PASS | 11.2K | 2.25M | 1.8K | 163 | 2.26M | $1.06 | 1.8m | 0.2 |
| 11 | PASS | 6.1K | 2.78M | 1.6K | 167 | 2.79M | $1.22 | 2.1m | 0.1 |
| 12 | PASS | 4.2K | 1.75M | 953 | 20 | 1.76M | $0.77 | 1.3m | 1.1 |
| 13 | PASS | 231.1K | 2.97M | 2.5K | 343 | 3.21M | $3.14 | 2.3m | 0.0 |
| 14 | PASS | 57.2K | 5.68M | 7.0K | 2.4K | 5.74M | $3.01 | 5.7m | 0.0 |
| 15 | PASS | 8.2K | 390.9K | 1.7K | 62 | 400.9K | $0.29 | 2.4m | 11.6 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 10.4K | 62.5K | 708 | 0 | 73.6K | $0.14 | 0.6m | 25.7 |
| 2 | PASS | 3.5K | 50.3K | 370 | 0 | 54.2K | $0.06 | 0.3m | 40.5 |
| 3 | PASS | 3.0K | 81.7K | 362 | 0 | 85.1K | $0.07 | 0.4m | 37.8 |
| 4 | PASS | 2.0K | 92.2K | 431 | 0 | 94.6K | $0.07 | 0.4m | 37.6 |
| 5 | PASS | 11.2K | 91.6K | 887 | 37 | 103.7K | $0.16 | 0.5m | 23.2 |
| 6 | PASS | 5.6K | 109.3K | 691 | 0 | 115.6K | $0.12 | 0.5m | 29.1 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 8.1K | 164.7K | 750 | 35 | 173.6K | $0.16 | 0.6m | 22.8 |
| 9 | PASS | 6.0K | 240.4K | 821 | 8 | 247.3K | $0.18 | 0.7m | 20.9 |
| 10 | PASS | 2.2K | 177.3K | 422 | 0 | 179.9K | $0.11 | 5.3m | 29.5 |
| 11 | PASS | 2.3K | 233.2K | 583 | 0 | 236.1K | $0.14 | 0.6m | 25.9 |
| 12 | PASS | 8.5K | 371.8K | 1.7K | 99 | 382.0K | $0.28 | 1.1m | 12.1 |
| 13 | PASS | 4.6K | 367.6K | 2.1K | 633 | 374.4K | $0.27 | 1.5m | 13.0 |
| 14 | PASS | 5.4K | 474.9K | 1.4K | 87 | 481.7K | $0.29 | 0.9m | 11.9 |
| 15 | PASS | 1.6K | 213.4K | 642 | 9 | 215.6K | $0.12 | 3.2m | 26.9 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 129.7K | 12.16M | 30.8K | 9.4K | 12.32M | $7.13 | 25.6m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 78.4K | 5.89M | 14.8K | 2.5K | 5.98M | $3.58 | 22.4m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 26.7K | 571.8K | 4.8K | 733 | 603.3K | $0.63 | 3.8m | 2.1 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 100.2K | 6.97M | 38.9K | 18.6K | 7.11M | $5.15 | 25.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 137.8K | 14.75M | 34.9K | 9.3K | 14.92M | $8.40 | 25.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 86.8K | 7.61M | 29.3K | 11.2K | 7.73M | $4.91 | 17.1m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 130.2K | 12.50M | 37.6K | 9.4K | 12.66M | $7.54 | 21.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 153.1K | 4.25M | 19.5K | 2.8K | 4.42M | $3.70 | 9.9m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 48.5K | 1.21M | 7.4K | 804 | 1.27M | $1.17 | 4.2m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 63.2K | 2.48M | 10.6K | 1.3K | 2.56M | $1.92 | 6.3m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 76.9K | 2.60M | 13.6K | 1.8K | 2.69M | $2.20 | 7.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 90.7K | 2.61M | 9.0K | 819 | 2.71M | $2.13 | 5.4m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 62.9K | 1.86M | 10.1K | 817 | 1.94M | $1.65 | 5.1m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 244.8K | 32.59M | 57.8K | 13.7K | 32.90M | $17.31 | 41.5m | 2.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 73.7K | 2.92M | 10.7K | 424 | 3.00M | $2.19 | 6.9m | 26.5 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 20.7K | 682.2K | 4.0K | 717 | 706.9K | $0.60 | 4.2m | 2.5 |
| 2 | PASS | 15.5K | 933.5K | 2.9K | 222 | 951.9K | $0.61 | 3.4m | 2.3 |
| 3 | PASS | 7.9K | 501.4K | 1.6K | 145 | 510.9K | $0.33 | 1.4m | 9.8 |
| 4 | PASS | 9.2K | 644.6K | 2.0K | 215 | 655.8K | $0.41 | 1.4m | 6.5 |
| 5 | PASS | 8.2K | 827.3K | 2.1K | 264 | 837.5K | $0.48 | 1.6m | 4.5 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 56.2K | 6.46M | 14.2K | 4.0K | 6.53M | $3.60 | 7.8m | 0.0 |
| 8 | PASS | 12.0K | 2.00M | 2.5K | 369 | 2.02M | $1.00 | 1.6m | 0.3 |
| 9 | PASS | 21.1K | 4.24M | 8.5K | 3.6K | 4.27M | $2.21 | 5.0m | 0.0 |
| 10 | PASS | 10.4K | 2.14M | 1.9K | 215 | 2.15M | $1.01 | 1.4m | 0.3 |
| 11 | PASS | 8.2K | 2.45M | 2.3K | 257 | 2.46M | $1.14 | 1.5m | 0.2 |
| 12 | PASS | 4.5K | 1.27M | 1.1K | 120 | 1.27M | $0.59 | 1.2m | 2.7 |
| 13 | PASS | 10.0K | 2.66M | 2.6K | 501 | 2.67M | $1.25 | 2.6m | 0.1 |
| 14 | PASS | 52.1K | 7.14M | 10.1K | 3.0K | 7.20M | $3.67 | 6.4m | 0.0 |
| 15 | PASS | 8.7K | 642.2K | 2.1K | 72 | 653.0K | $0.41 | 2.0m | 6.4 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 8.4K | 75.0K | 768 | 0 | 84.2K | $0.13 | 0.5m | 27.3 |
| 2 | PASS | 2.4K | 84.1K | 334 | 0 | 86.8K | $0.07 | 0.3m | 42.0 |
| 3 | PASS | 3.0K | 94.8K | 341 | 0 | 98.2K | $0.08 | 0.3m | 39.4 |
| 4 | PASS | 17.9K | 89.1K | 426 | 0 | 107.5K | $0.20 | 0.3m | 23.9 |
| 5 | FAIL | 2.8K | 143.6K | 794 | 18 | 147.2K | $0.11 | 0.5m | 30.0 |
| 6 | PASS | 2.9K | 159.1K | 658 | 0 | 162.6K | $0.11 | 0.4m | 30.7 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 6.6K | 224.1K | 781 | 46 | 231.6K | $0.17 | 0.5m | 22.0 |
| 9 | PASS | 5.2K | 260.4K | 793 | 0 | 266.4K | $0.18 | 0.5m | 21.5 |
| 10 | PASS | 2.1K | 187.8K | 367 | 0 | 190.2K | $0.11 | 0.3m | 33.2 |
| 11 | PASS | 1.8K | 196.4K | 509 | 0 | 198.7K | $0.11 | 0.4m | 31.6 |
| 12 | PASS | 8.7K | 442.4K | 1.9K | 83 | 453.0K | $0.32 | 1.0m | 10.0 |
| 13 | PASS | 5.4K | 252.2K | 1.1K | 227 | 258.6K | $0.19 | 0.7m | 20.0 |
| 14 | PASS | 5.1K | 419.6K | 1.3K | 50 | 426.0K | $0.26 | 0.8m | 13.8 |
| 15 | PASS | 1.3K | 292.1K | 661 | 0 | 294.0K | $0.15 | 0.4m | 25.6 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 117.2K | 10.38M | 34.0K | 12.9K | 10.53M | $6.45 | 17.3m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 79.1K | 7.74M | 19.3K | 3.6K | 7.84M | $4.50 | 23.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 20.9K | 487.8K | 3.7K | 417 | 512.4K | $0.51 | 2.5m | 3.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 85.6K | 6.73M | 30.7K | 13.7K | 6.84M | $4.60 | 15.7m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 148.1K | 14.81M | 43.8K | 14.5K | 15.00M | $8.86 | 22.3m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 102.0K | 6.76M | 20.6K | 5.8K | 6.88M | $4.34 | 11.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 142.1K | 12.68M | 39.7K | 10.0K | 12.86M | $7.80 | 18.4m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 49.9K | 1.96M | 12.8K | 1.1K | 2.02M | $1.70 | 5.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 56.2K | 765.4K | 6.3K | 389 | 828.0K | $1.01 | 3.5m | 0.3 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 73.7K | 1.87M | 9.1K | 610 | 1.96M | $1.70 | 5.0m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 76.7K | 3.65M | 15.8K | 1.5K | 3.74M | $2.70 | 9.2m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 82.4K | 2.81M | 12.1K | 1.4K | 2.90M | $2.27 | 7.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 57.1K | 1.85M | 9.8K | 531 | 1.92M | $1.59 | 5.3m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 274.6K | 34.85M | 48.2K | 9.2K | 35.17M | $18.07 | 47.4m | 1.0 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 59.1K | 3.11M | 11.7K | 718 | 3.18M | $2.19 | 8.0m | 26.7 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 23.7K | 849.8K | 3.6K | 373 | 877.1K | $0.67 | 5.6m | 1.7 |
| 2 | PASS | 28.9K | 1.95M | 4.3K | 417 | 1.98M | $1.18 | 7.7m | 0.1 |
| 3 | PASS | 9.8K | 692.0K | 1.8K | 157 | 703.6K | $0.43 | 1.5m | 5.9 |
| 4 | PASS | 18.8K | 1.14M | 3.0K | 848 | 1.16M | $0.73 | 2.2m | 1.3 |
| 5 | PASS | 11.6K | 1.18M | 2.4K | 508 | 1.19M | $0.66 | 1.8m | 1.9 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 52.7K | 4.43M | 7.5K | 1.4K | 4.49M | $2.49 | 6.2m | 0.0 |
| 8 | PASS | 10.8K | 1.51M | 2.3K | 539 | 1.52M | $0.78 | 1.8m | 1.0 |
| 9 | PASS | 26.3K | 3.93M | 5.9K | 1.4K | 3.97M | $2.02 | 4.4m | 0.0 |
| 10 | PASS | 11.0K | 2.04M | 1.7K | 182 | 2.05M | $0.97 | 1.6m | 0.4 |
| 11 | PASS | 9.7K | 2.53M | 2.2K | 174 | 2.54M | $1.18 | 1.6m | 0.1 |
| 12 | PASS | 5.1K | 1.61M | 1.0K | 52 | 1.62M | $0.73 | 1.5m | 1.3 |
| 13 | PASS | 11.0K | 2.72M | 2.0K | 199 | 2.73M | $1.26 | 2.3m | 0.1 |
| 14 | PASS | 42.8K | 6.60M | 8.0K | 2.6K | 6.65M | $3.31 | 5.7m | 0.0 |
| 15 | PASS | 12.3K | 3.67M | 2.7K | 420 | 3.68M | $1.67 | 3.4m | 0.0 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 6.2K | 87.8K | 853 | 0 | 94.9K | $0.12 | 0.7m | 27.9 |
| 2 | PASS | 2.5K | 55.8K | 369 | 0 | 58.6K | $0.06 | 0.3m | 42.7 |
| 3 | PASS | 3.1K | 87.3K | 354 | 0 | 90.8K | $0.07 | 0.3m | 38.5 |
| 4 | PASS | 2.0K | 98.0K | 439 | 0 | 100.5K | $0.07 | 0.4m | 37.4 |
| 5 | FAIL | 2.4K | 135.3K | 775 | 21 | 138.5K | $0.10 | 0.5m | 30.9 |
| 6 | PASS | 2.9K | 150.0K | 696 | 0 | 153.6K | $0.11 | 0.5m | 30.4 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.0K | 251.3K | 946 | 31 | 259.2K | $0.19 | 0.7m | 19.3 |
| 9 | PASS | 6.2K | 254.8K | 744 | 0 | 261.8K | $0.18 | 0.7m | 20.4 |
| 10 | PASS | 2.1K | 186.0K | 465 | 0 | 188.5K | $0.11 | 0.3m | 33.4 |
| 11 | PASS | 1.9K | 243.1K | 581 | 0 | 245.5K | $0.14 | 0.4m | 28.4 |
| 12 | PASS | 11.6K | 570.9K | 2.2K | 127 | 584.7K | $0.41 | 1.3m | 6.5 |
| 13 | PASS | 4.1K | 260.0K | 1.3K | 427 | 265.3K | $0.19 | 0.8m | 19.7 |
| 14 | PASS | 5.7K | 429.4K | 1.4K | 112 | 436.6K | $0.27 | 0.8m | 12.9 |
| 15 | PASS | 1.4K | 301.7K | 644 | 0 | 303.8K | $0.16 | 0.4m | 24.8 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 123.8K | 8.14M | 27.5K | 6.4K | 8.29M | $5.35 | 24.1m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 112.2K | 8.11M | 24.3K | 5.4K | 8.24M | $5.11 | 23.4m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 36.2K | 887.3K | 4.6K | 830 | 928.1K | $0.83 | 3.0m | 0.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 296.2K | 11.63M | 51.9K | 29.6K | 11.97M | $9.10 | 26.4m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 371.2K | 28.43M | 68.2K | 32.6K | 28.87M | $17.07 | 35.8m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 89.7K | 7.27M | 31.0K | 13.2K | 7.39M | $4.87 | 29.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 150.3K | 14.34M | 41.9K | 12.2K | 14.53M | $8.61 | 33.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 105.2K | 2.53M | 16.1K | 2.4K | 2.65M | $2.50 | 12.2m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 45.6K | 1.47M | 7.5K | 533 | 1.52M | $1.25 | 6.1m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 66.2K | 2.56M | 10.5K | 1.6K | 2.63M | $1.97 | 8.1m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 94.5K | 3.17M | 15.5K | 1.6K | 3.28M | $2.64 | 17.4m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 47.0K | 1.61M | 8.2K | 803 | 1.66M | $1.35 | 5.7m | 0.1 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 66.5K | 1.85M | 10.8K | 1.0K | 1.93M | $1.71 | 9.2m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 290.0K | 35.65M | 56.8K | 13.0K | 36.00M | $18.85 | 64.1m | 1.1 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 108.3K | 3.17M | 11.1K | 489 | 3.29M | $2.58 | 8.9m | 22.2 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 55.8K | 926.1K | 4.3K | 642 | 986.1K | $0.99 | 6.2m | 0.4 |
| 2 | PASS | 19.7K | 1.64M | 4.2K | 400 | 1.66M | $0.98 | 5.0m | 0.4 |
| 3 | PASS | 6.1K | 622.0K | 1.6K | 203 | 629.7K | $0.36 | 1.7m | 8.1 |
| 4 | PASS | 26.7K | 2.20M | 5.5K | 1.6K | 2.23M | $1.31 | 4.4m | 0.1 |
| 5 | PASS | 13.1K | 1.44M | 2.6K | 536 | 1.46M | $0.78 | 3.1m | 1.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 48.5K | 6.32M | 12.8K | 4.4K | 6.38M | $3.43 | 13.5m | 0.0 |
| 8 | PASS | 11.1K | 2.46M | 3.1K | 709 | 2.48M | $1.20 | 3.5m | 0.1 |
| 9 | PASS | 20.6K | 4.53M | 7.2K | 2.5K | 4.56M | $2.27 | 7.1m | 0.0 |
| 10 | PASS | 10.4K | 3.22M | 2.4K | 427 | 3.23M | $1.46 | 3.9m | 0.0 |
| 11 | PASS | 11.3K | 3.38M | 2.5K | 284 | 3.40M | $1.54 | 2.8m | 0.0 |
| 12 | PASS | 5.3K | 2.11M | 1.2K | 96 | 2.12M | $0.93 | 2.0m | 0.5 |
| 13 | PASS | 9.9K | 3.18M | 2.4K | 350 | 3.19M | $1.45 | 2.8m | 0.0 |
| 14 | PASS | 40.7K | 2.89M | 4.9K | 619 | 2.94M | $1.68 | 5.4m | 0.0 |
| 15 | PASS | 10.9K | 731.6K | 2.2K | 147 | 744.8K | $0.47 | 2.7m | 4.8 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 20.9K | 61.4K | 674 | 0 | 83.0K | $0.22 | 0.6m | 17.4 |
| 2 | PASS | 2.5K | 82.6K | 361 | 0 | 85.5K | $0.07 | 0.4m | 37.5 |
| 3 | PASS | 15.3K | 82.0K | 362 | 0 | 97.7K | $0.17 | 0.4m | 24.7 |
| 4 | PASS | 4.1K | 102.9K | 445 | 0 | 107.4K | $0.09 | 0.3m | 36.0 |
| 5 | FAIL | 2.7K | 143.4K | 803 | 22 | 146.9K | $0.11 | 0.7m | 29.0 |
| 6 | PASS | 5.8K | 156.2K | 736 | 0 | 162.7K | $0.14 | 0.6m | 25.6 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 8.7K | 216.4K | 960 | 46 | 226.1K | $0.19 | 0.6m | 19.3 |
| 9 | PASS | 18.2K | 290.4K | 875 | 27 | 309.6K | $0.30 | 0.7m | 11.7 |
| 10 | PASS | 5.0K | 281.5K | 553 | 0 | 287.0K | $0.17 | 0.6m | 21.3 |
| 11 | PASS | 4.6K | 245.6K | 530 | 0 | 250.8K | $0.16 | 0.4m | 24.7 |
| 12 | PASS | 9.3K | 398.2K | 1.7K | 58 | 409.2K | $0.30 | 1.2m | 11.0 |
| 13 | PASS | 4.7K | 388.1K | 1.3K | 274 | 394.1K | $0.24 | 1.0m | 14.8 |
| 14 | PASS | 5.4K | 423.7K | 1.2K | 62 | 430.3K | $0.26 | 0.8m | 13.7 |
| 15 | PASS | 937 | 295.6K | 585 | 0 | 297.1K | $0.15 | 0.6m | 24.5 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 96.6K | 6.73M | 18.5K | 4.7K | 6.85M | $4.21 | 15.1m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 98.5K | 9.52M | 27.7K | 9.7K | 9.64M | $5.70 | 23.9m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 16.3K | 259.3K | 2.6K | 224 | 278.3K | $0.34 | 2.2m | 9.2 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 128.4K | 8.90M | 38.0K | 18.1K | 9.07M | $6.11 | 23.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 116.7K | 8.85M | 30.0K | 8.0K | 9.00M | $5.68 | 23.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 118.4K | 7.44M | 30.8K | 11.0K | 7.59M | $5.15 | 22.0m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 141.5K | 11.77M | 33.5K | 8.2K | 11.94M | $7.18 | 22.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 68.0K | 2.50M | 14.2K | 1.4K | 2.58M | $2.11 | 8.7m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 57.4K | 998.3K | 7.4K | 603 | 1.06M | $1.15 | 4.2m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 53.1K | 1.22M | 7.7K | 534 | 1.29M | $1.22 | 4.6m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 66.7K | 3.38M | 13.1K | 1.2K | 3.46M | $2.41 | 9.1m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 55.8K | 1.92M | 8.8K | 721 | 1.98M | $1.57 | 5.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 74.9K | 3.33M | 12.4K | 1.1K | 3.41M | $2.43 | 9.8m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 311.2K | 34.16M | 51.4K | 8.8K | 34.53M | $18.21 | 38.8m | 0.8 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 63.6K | 3.24M | 12.1K | 794 | 3.32M | $2.29 | 8.5m | 25.2 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 33.2K | 622.3K | 3.6K | 622 | 659.2K | $0.66 | 3.7m | 1.8 |
| 2 | PASS | 27.8K | 1.23M | 3.9K | 226 | 1.26M | $0.87 | 3.6m | 0.6 |
| 3 | PASS | 8.6K | 781.1K | 1.8K | 250 | 791.4K | $0.45 | 1.5m | 5.2 |
| 4 | PASS | 21.3K | 1.59M | 4.4K | 1.2K | 1.61M | $0.98 | 2.8m | 0.4 |
| 5 | PASS | 10.4K | 1.37M | 2.5K | 546 | 1.38M | $0.73 | 1.6m | 1.3 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 54.7K | 6.62M | 10.9K | 2.5K | 6.69M | $3.52 | 6.7m | 0.0 |
| 8 | PASS | 12.9K | 2.57M | 2.8K | 570 | 2.59M | $1.24 | 2.1m | 0.1 |
| 9 | PASS | 17.3K | 4.07M | 6.0K | 1.5K | 4.09M | $2.01 | 3.7m | 0.0 |
| 10 | PASS | 12.2K | 2.84M | 1.9K | 198 | 2.85M | $1.31 | 1.5m | 0.1 |
| 11 | PASS | 8.9K | 2.98M | 2.1K | 312 | 2.99M | $1.35 | 1.7m | 0.1 |
| 12 | PASS | 4.5K | 1.90M | 1.1K | 42 | 1.90M | $0.84 | 1.5m | 0.8 |
| 13 | PASS | 10.8K | 3.20M | 2.4K | 321 | 3.21M | $1.46 | 2.2m | 0.0 |
| 14 | PASS | 43.3K | 3.49M | 5.4K | 536 | 3.54M | $1.96 | 4.3m | 0.0 |
| 15 | PASS | 45.5K | 914.6K | 2.5K | 106 | 962.6K | $0.83 | 2.0m | 0.8 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 16.9K | 75.3K | 966 | 0 | 93.1K | $0.20 | 0.7m | 18.4 |
| 2 | PASS | 2.5K | 74.4K | 332 | 0 | 77.2K | $0.06 | 0.4m | 39.4 |
| 3 | PASS | 2.9K | 85.8K | 337 | 0 | 89.0K | $0.07 | 0.4m | 38.3 |
| 4 | PASS | 2.0K | 96.0K | 426 | 0 | 98.4K | $0.07 | 0.4m | 38.1 |
| 5 | FAIL | 2.3K | 132.5K | 1.3K | 161 | 136.0K | $0.12 | 0.7m | 27.4 |
| 6 | PASS | 2.9K | 179.3K | 751 | 0 | 182.9K | $0.12 | 0.5m | 27.8 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 4.9K | 276.6K | 814 | 14 | 282.3K | $0.18 | 0.7m | 20.4 |
| 9 | PASS | 5.3K | 278.3K | 871 | 0 | 284.4K | $0.19 | 0.7m | 19.7 |
| 10 | PASS | 2.0K | 172.9K | 405 | 0 | 175.3K | $0.10 | 0.4m | 33.5 |
| 11 | PASS | 1.8K | 226.0K | 509 | 0 | 228.4K | $0.13 | 0.5m | 28.1 |
| 12 | PASS | 9.5K | 416.0K | 1.9K | 81 | 427.4K | $0.32 | 1.1m | 10.1 |
| 13 | PASS | 4.2K | 421.8K | 1.5K | 495 | 427.4K | $0.26 | 1.0m | 13.5 |
| 14 | PASS | 5.3K | 530.7K | 1.3K | 43 | 537.3K | $0.31 | 0.9m | 10.9 |
| 15 | PASS | 1.2K | 276.9K | 652 | 0 | 278.8K | $0.15 | 0.4m | 26.8 |

[Validation and retries for both clients](octomind-gpt-6.2-astra.md#validation-and-retries).
