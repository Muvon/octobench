# GOLD rounds — octomind gpt-6.2-astra

_Generated 2026-12-01 19:55Z by `scripts/gold_rounds_report.py`; do not hand-edit._
Rounds recorded: 5. The aggregate is in [BENCHMARK.md](../../../BENCHMARK.md) (GOLD section).

Run dates: 2026-11-30 – 2026-12-01 UTC. octomind 0.76.3, model gpt-6.2-astra.

Total tokens = fresh input + cache read + output (+ reasoning only where a client
reports it separately; Codex output already includes reasoning). Agent time excludes
setup, validation and judging. Unscored long-run turns are excluded from every sum.
Eff. score is the mean harness efficiency score (0-100, compute_efficiency_score:
exponential decay of agent time and cost); it is diagnostic and absolute.
Missing evidence is UNKNOWN, never zero.

## Per round

| Round | One-shots passed | Sequence turns passed | Unscored turns | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 11/13 | 27/28 | 2 | 1.64M | 54.49M | 192.4K | 32.4K | 56.35M | $44.08 | 281.8m | 6.1 |
| r2 | 10/13 | 27/28 | 2 | 1.56M | 51.10M | 188.2K | 25.5K | 52.88M | $41.70 | 221.2m | 6.4 |
| r3 | 10/13 | 27/28 | 2 | 1.54M | 51.20M | 191.2K | 31.5K | 52.96M | $41.89 | 214.9m | 5.4 |
| r4 | 11/13 | 27/28 | 2 | 1.66M | 54.28M | 196.7K | 33.9K | 56.17M | $44.40 | 274.1m | 5.8 |
| r5 | 11/13 | 26/28 | 2 | 1.66M | 52.13M | 188.8K | 23.3K | 54.00M | $42.82 | 231.5m | 5.8 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 5/5 rounds | 3.95M | $3.05 | 22.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 3.13M | $2.42 | 25.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 630.0K | $0.74 | 3.8m | 2.5 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 3.98M | $3.57 | 17.5m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 3/5 rounds | 4.05M | $3.41 | 17.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 3.66M | $2.68 | 16.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 0/5 rounds | 4.09M | $3.44 | 13.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 2.21M | $1.96 | 10.9m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 853.7K | $0.93 | 5.1m | 0.7 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 1.30M | $1.33 | 6.9m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 1.68M | $1.54 | 9.0m | 0.1 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 1.93M | $1.64 | 7.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 2.10M | $2.08 | 8.1m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 69/70 turns | 13.94M | $9.41 | 51.2m | 4.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 65/70 turns | 6.32M | $4.49 | 17.1m | 12.8 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 148.4K | 4.94M | 14.0K | 2.3K | 5.10M | $3.82 | 44.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 92.1K | 2.86M | 8.6K | 981 | 2.96M | $2.28 | 25.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 48.9K | 1.11M | 5.6K | 1.8K | 1.17M | $1.14 | 10.1m | 0.2 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 133.5K | 4.20M | 16.0K | 5.9K | 4.36M | $3.64 | 21.8m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 143.9K | 4.51M | 17.2K | 2.9K | 4.67M | $3.78 | 22.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 75.8K | 3.31M | 10.9K | 4.0K | 3.40M | $2.53 | 17.1m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 126.1K | 3.46M | 13.1K | 1.0K | 3.60M | $2.98 | 12.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 70.3K | 2.13M | 11.8K | 1.7K | 2.21M | $1.96 | 10.9m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 36.0K | 572.5K | 5.1K | 463 | 614.2K | $0.74 | 4.5m | 1.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 45.7K | 1.30M | 8.4K | 1.1K | 1.35M | $1.27 | 9.1m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 47.5K | 1.41M | 10.0K | 267 | 1.47M | $1.37 | 8.8m | 0.1 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 74.5K | 1.85M | 6.9K | 635 | 1.93M | $1.64 | 7.3m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 145.9K | 1.95M | 8.6K | 816 | 2.11M | $2.33 | 8.1m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 325.1K | 14.04M | 38.4K | 7.7K | 14.41M | $10.10 | 59.3m | 4.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 121.7K | 6.85M | 17.8K | 834 | 6.99M | $4.49 | 19.8m | 13.4 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 36.5K | 436.7K | 2.5K | 450 | 476.1K | $0.59 | 5.1m | 2.6 |
| 2 | PASS | 54.2K | 1.05M | 3.2K | 203 | 1.10M | $0.99 | 7.6m | 0.4 |
| 3 | PASS | 9.4K | 775.8K | 2.0K | 272 | 787.5K | $0.48 | 3.2m | 4.6 |
| 4 | PASS | 31.8K | 3.15M | 5.4K | 5.7K | 3.20M | $1.96 | 9.8m | 0.0 |
| 5 | PASS | 31.0K | 737.2K | 2.6K | 48 | 770.8K | $0.66 | 3.1m | 1.9 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 55.9K | 1.45M | 5.1K | 241 | 1.51M | $1.25 | 5.9m | 0.1 |
| 8 | PASS | 11.4K | 1.00M | 2.5K | 119 | 1.01M | $0.60 | 3.0m | 2.5 |
| 9 | PASS | 17.5K | 1.50M | 3.2K | 267 | 1.52M | $0.88 | 3.8m | 0.6 |
| 10 | PASS | 17.3K | 812.5K | 2.0K | 72 | 831.9K | $0.55 | 3.0m | 3.1 |
| 11 | PASS | 11.1K | 321.0K | 1.6K | 28 | 333.8K | $0.29 | 2.1m | 12.0 |
| 12 | PASS | 6.8K | 335.9K | 1.2K | 0 | 343.9K | $0.24 | 2.4m | 15.1 |
| 13 | PASS | 9.0K | 380.7K | 1.3K | 9 | 390.9K | $0.28 | 2.5m | 12.5 |
| 14 | PASS | 25.9K | 1.40M | 4.0K | 263 | 1.43M | $0.94 | 4.7m | 0.5 |
| 15 | PASS | 7.4K | 686.1K | 1.7K | 62 | 695.3K | $0.41 | 3.2m | 6.5 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 28.5K | 99.2K | 1.1K | 0 | 128.7K | $0.31 | 1.5m | 10.5 |
| 2 | PASS | 5.1K | 72.1K | 406 | 0 | 77.5K | $0.09 | 1.0m | 32.4 |
| 3 | PASS | 7.1K | 145.4K | 657 | 0 | 153.2K | $0.14 | 1.1m | 24.3 |
| 4 | PASS | 7.4K | 223.5K | 1.2K | 0 | 232.0K | $0.20 | 1.3m | 18.7 |
| 5 | FAIL | 5.0K | 299.1K | 1.5K | 60 | 305.7K | $0.22 | 1.5m | 16.3 |
| 6 | PASS | 8.0K | 317.7K | 1.2K | 0 | 326.9K | $0.24 | 1.0m | 15.1 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.1K | 257.7K | 754 | 83 | 265.6K | $0.20 | 1.1m | 18.8 |
| 9 | PASS | 11.0K | 556.4K | 1.2K | 0 | 568.6K | $0.36 | 1.6m | 8.3 |
| 10 | PASS | 4.6K | 549.8K | 1.2K | 0 | 555.6K | $0.30 | 1.0m | 10.9 |
| 11 | PASS | 3.4K | 507.5K | 985 | 0 | 511.9K | $0.27 | 1.0m | 12.9 |
| 12 | PASS | 13.4K | 1.48M | 3.4K | 271 | 1.50M | $0.85 | 3.3m | 0.7 |
| 13 | PASS | 7.3K | 652.4K | 1.3K | 351 | 661.3K | $0.38 | 1.5m | 7.3 |
| 14 | PASS | 10.5K | 925.6K | 1.9K | 69 | 938.0K | $0.54 | 1.7m | 3.4 |
| 15 | PASS | 3.2K | 763.1K | 1.2K | 0 | 767.5K | $0.38 | 1.2m | 7.4 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 114.9K | 3.24M | 10.6K | 1.0K | 3.37M | $2.70 | 30.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 111.2K | 3.58M | 12.1K | 1.4K | 3.71M | $2.87 | 23.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 34.1K | 594.0K | 5.0K | 703 | 633.8K | $0.74 | 4.9m | 1.2 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 139.5K | 3.40M | 13.5K | 4.2K | 3.56M | $3.20 | 14.7m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 140.4K | 3.87M | 13.8K | 2.9K | 4.03M | $3.36 | 17.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 80.1K | 3.57M | 11.3K | 4.0K | 3.66M | $2.68 | 12.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 141.1K | 3.69M | 15.0K | 2.0K | 3.85M | $3.31 | 13.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 63.4K | 1.68M | 12.1K | 696 | 1.76M | $1.69 | 7.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 35.7K | 572.8K | 4.7K | 296 | 613.5K | $0.72 | 4.0m | 1.4 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 56.7K | 1.23M | 8.0K | 1.4K | 1.30M | $1.33 | 6.9m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 49.7K | 1.81M | 10.5K | 476 | 1.87M | $1.57 | 9.7m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 67.2K | 1.64M | 6.8K | 524 | 1.72M | $1.49 | 5.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 111.3K | 1.98M | 9.2K | 495 | 2.10M | $2.08 | 7.1m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 305.9K | 14.36M | 37.7K | 4.3K | 14.71M | $9.92 | 47.1m | 3.9 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 111.5K | 5.87M | 17.8K | 1.0K | 6.00M | $4.03 | 16.2m | 14.7 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 35.9K | 511.4K | 2.8K | 492 | 550.6K | $0.63 | 4.0m | 2.1 |
| 2 | PASS | 29.1K | 1.84M | 4.4K | 391 | 1.87M | $1.17 | 6.9m | 0.1 |
| 3 | PASS | 13.5K | 1.69M | 3.6K | 634 | 1.70M | $0.95 | 4.1m | 0.4 |
| 4 | PASS | 44.0K | 1.59M | 3.7K | 1.1K | 1.64M | $1.18 | 4.0m | 0.1 |
| 5 | PASS | 32.2K | 511.6K | 2.0K | 99 | 545.9K | $0.55 | 2.5m | 3.2 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 29.0K | 1.38M | 4.7K | 425 | 1.41M | $0.99 | 4.7m | 0.3 |
| 8 | PASS | 7.3K | 593.8K | 1.6K | 173 | 602.9K | $0.37 | 1.6m | 8.0 |
| 9 | PASS | 14.1K | 1.22M | 2.7K | 323 | 1.23M | $0.72 | 3.0m | 1.4 |
| 10 | PASS | 37.6K | 1.03M | 2.3K | 146 | 1.07M | $0.82 | 2.7m | 0.8 |
| 11 | PASS | 8.4K | 531.5K | 1.8K | 32 | 541.7K | $0.36 | 2.0m | 8.5 |
| 12 | PASS | 5.6K | 400.9K | 1.5K | 0 | 408.0K | $0.27 | 2.2m | 13.3 |
| 13 | PASS | 10.0K | 424.8K | 1.3K | 65 | 436.3K | $0.31 | 2.6m | 10.7 |
| 14 | PASS | 30.9K | 1.90M | 4.0K | 408 | 1.93M | $1.19 | 4.4m | 0.1 |
| 15 | PASS | 8.2K | 748.4K | 1.5K | 45 | 758.2K | $0.43 | 2.5m | 5.8 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.3K | 75.0K | 762 | 0 | 91.1K | $0.19 | 1.0m | 19.8 |
| 2 | PASS | 6.5K | 90.9K | 560 | 0 | 97.9K | $0.11 | 1.1m | 28.5 |
| 3 | PASS | 5.6K | 196.0K | 1.0K | 0 | 202.5K | $0.16 | 0.9m | 22.0 |
| 4 | PASS | 5.4K | 181.4K | 959 | 0 | 187.7K | $0.16 | 1.0m | 23.0 |
| 5 | FAIL | 4.7K | 281.1K | 1.3K | 65 | 287.1K | $0.21 | 1.1m | 17.8 |
| 6 | PASS | 7.1K | 292.6K | 1.1K | 0 | 300.8K | $0.22 | 0.9m | 16.7 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.4K | 485.6K | 1.6K | 208 | 494.8K | $0.33 | 1.6m | 9.7 |
| 9 | PASS | 6.8K | 504.1K | 1.2K | 0 | 512.1K | $0.31 | 1.1m | 10.8 |
| 10 | PASS | 4.8K | 368.1K | 747 | 0 | 373.6K | $0.22 | 0.9m | 17.0 |
| 11 | PASS | 3.9K | 519.4K | 1.1K | 0 | 524.4K | $0.28 | 0.9m | 12.1 |
| 12 | PASS | 12.1K | 894.5K | 2.8K | 98 | 909.5K | $0.58 | 2.0m | 2.8 |
| 13 | PASS | 9.6K | 775.3K | 1.3K | 213 | 786.4K | $0.45 | 1.2m | 5.2 |
| 14 | PASS | 10.2K | 1.06M | 2.1K | 440 | 1.07M | $0.61 | 1.8m | 2.3 |
| 15 | PASS | 12.4K | 142.6K | 1.1K | 0 | 156.1K | $0.21 | 0.9m | 17.9 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 117.7K | 3.82M | 12.6K | 1.7K | 3.95M | $3.05 | 15.7m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 91.5K | 3.61M | 12.6K | 2.3K | 3.72M | $2.78 | 29.9m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 28.5K | 330.4K | 2.6K | 182 | 361.7K | $0.48 | 2.3m | 4.6 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 123.0K | 3.77M | 16.3K | 5.4K | 3.92M | $3.38 | 16.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 133.7K | 3.87M | 13.6K | 2.3K | 4.02M | $3.27 | 14.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 106.2K | 4.36M | 14.7K | 9.5K | 4.49M | $3.58 | 16.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 131.7K | 4.84M | 17.5K | 2.7K | 4.99M | $3.81 | 13.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 57.9K | 1.39M | 10.6K | 529 | 1.45M | $1.47 | 6.5m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 41.7K | 816.9K | 6.2K | 377 | 865.1K | $0.93 | 5.1m | 0.5 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 41.3K | 711.0K | 6.7K | 1.0K | 760.0K | $0.93 | 5.4m | 0.5 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 49.8K | 1.62M | 11.5K | 658 | 1.68M | $1.54 | 9.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 66.0K | 2.28M | 9.9K | 719 | 2.36M | $1.87 | 8.6m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 79.2K | 1.49M | 7.9K | 477 | 1.58M | $1.57 | 5.2m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 264.4K | 12.19M | 31.6K | 2.6K | 12.49M | $8.40 | 49.4m | 4.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 204.4K | 6.10M | 16.7K | 986 | 6.32M | $4.82 | 15.4m | 11.2 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 27.1K | 409.9K | 2.3K | 397 | 439.7K | $0.49 | 4.7m | 4.3 |
| 2 | PASS | 16.4K | 877.4K | 2.9K | 43 | 896.8K | $0.60 | 5.7m | 2.5 |
| 3 | PASS | 8.8K | 621.2K | 1.8K | 96 | 631.9K | $0.40 | 2.9m | 6.9 |
| 4 | PASS | 18.3K | 1.62M | 3.3K | 1.1K | 1.65M | $0.97 | 4.7m | 0.4 |
| 5 | PASS | 13.1K | 1.39M | 2.2K | 241 | 1.40M | $0.76 | 3.4m | 1.1 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 54.1K | 1.36M | 4.3K | 209 | 1.42M | $1.17 | 5.6m | 0.1 |
| 8 | PASS | 46.7K | 671.1K | 2.2K | 121 | 720.1K | $0.74 | 2.5m | 1.3 |
| 9 | PASS | 12.2K | 622.0K | 2.4K | 149 | 636.6K | $0.45 | 2.6m | 5.3 |
| 10 | PASS | 7.6K | 866.2K | 1.9K | 51 | 875.8K | $0.49 | 2.6m | 4.3 |
| 11 | PASS | 8.9K | 877.3K | 1.6K | 41 | 887.9K | $0.49 | 2.3m | 4.3 |
| 12 | PASS | 9.3K | 1.17M | 1.9K | 87 | 1.18M | $0.62 | 2.4m | 2.2 |
| 13 | PASS | 21.9K | 1.02M | 1.6K | 71 | 1.04M | $0.66 | 3.5m | 1.8 |
| 14 | PASS | 7.9K | 249.3K | 1.3K | 28 | 258.6K | $0.22 | 2.3m | 16.7 |
| 15 | PASS | 12.1K | 441.3K | 1.8K | 13 | 455.3K | $0.35 | 4.1m | 8.7 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 18.4K | 82.6K | 851 | 0 | 101.8K | $0.22 | 1.0m | 16.9 |
| 2 | PASS | 5.7K | 82.2K | 411 | 0 | 88.3K | $0.10 | 0.5m | 31.8 |
| 3 | PASS | 29.9K | 194.8K | 1.1K | 0 | 225.8K | $0.36 | 1.0m | 8.2 |
| 4 | PASS | 19.9K | 225.5K | 1.1K | 0 | 246.6K | $0.30 | 1.0m | 11.3 |
| 5 | FAIL | 9.8K | 346.9K | 1.4K | 121 | 358.2K | $0.28 | 1.4m | 12.2 |
| 6 | PASS | 13.2K | 366.6K | 1.1K | 0 | 381.0K | $0.30 | 0.9m | 11.3 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 14.2K | 467.8K | 1.2K | 72 | 483.3K | $0.35 | 1.3m | 8.5 |
| 9 | PASS | 8.2K | 534.5K | 1.1K | 0 | 543.8K | $0.32 | 0.9m | 9.9 |
| 10 | PASS | 4.8K | 520.8K | 1.1K | 0 | 526.7K | $0.29 | 1.0m | 11.6 |
| 11 | PASS | 3.8K | 412.8K | 802 | 0 | 417.4K | $0.23 | 0.9m | 15.8 |
| 12 | PASS | 34.4K | 824.8K | 2.6K | 133 | 862.0K | $0.72 | 1.8m | 1.4 |
| 13 | PASS | 12.1K | 595.3K | 1.2K | 392 | 609.0K | $0.40 | 1.2m | 6.8 |
| 14 | PASS | 22.7K | 843.8K | 1.6K | 268 | 868.3K | $0.60 | 1.6m | 2.5 |
| 15 | PASS | 7.0K | 601.7K | 1.0K | 0 | 609.8K | $0.34 | 1.0m | 9.0 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 151.2K | 3.99M | 12.7K | 1.5K | 4.15M | $3.39 | 22.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 90.5K | 2.82M | 9.8K | 1.2K | 2.92M | $2.30 | 30.5m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 25.4K | 302.3K | 2.4K | 258 | 330.4K | $0.44 | 2.5m | 5.6 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 143.6K | 4.19M | 17.8K | 6.2K | 4.36M | $3.79 | 21.2m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 146.7K | 3.89M | 14.5K | 2.2K | 4.05M | $3.41 | 13.8m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 111.2K | 5.60M | 14.2K | 5.6K | 5.74M | $3.93 | 24.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 123.9K | 3.95M | 18.6K | 2.7K | 4.09M | $3.44 | 22.5m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 114.1K | 3.09M | 16.4K | 4.1K | 3.22M | $2.98 | 17.5m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 74.4K | 806.8K | 6.2K | 353 | 887.7K | $1.18 | 6.7m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 50.1K | 1.71M | 9.6K | 1.4K | 1.77M | $1.53 | 12.8m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 43.4K | 997.2K | 7.8K | 248 | 1.05M | $1.08 | 8.7m | 0.2 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 62.3K | 1.10M | 6.9K | 458 | 1.17M | $1.24 | 7.5m | 0.1 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 64.7K | 1.74M | 9.1K | 1.1K | 1.81M | $1.62 | 8.1m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 284.4K | 13.61M | 35.0K | 5.8K | 13.94M | $9.40 | 57.7m | 5.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 171.9K | 6.49M | 15.7K | 855 | 6.68M | $4.67 | 17.1m | 11.0 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 33.5K | 400.3K | 2.2K | 423 | 436.4K | $0.54 | 4.9m | 3.4 |
| 2 | PASS | 17.3K | 763.9K | 2.4K | 17 | 783.6K | $0.54 | 4.9m | 3.3 |
| 3 | PASS | 8.7K | 610.8K | 1.6K | 152 | 621.3K | $0.39 | 2.6m | 7.2 |
| 4 | PASS | 31.6K | 3.01M | 5.4K | 3.2K | 3.05M | $1.80 | 7.8m | 0.0 |
| 5 | PASS | 48.8K | 1.13M | 2.5K | 252 | 1.18M | $0.96 | 4.1m | 0.4 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 49.0K | 1.37M | 5.5K | 519 | 1.43M | $1.18 | 9.3m | 0.1 |
| 8 | PASS | 14.6K | 911.4K | 2.0K | 224 | 928.2K | $0.57 | 2.4m | 2.8 |
| 9 | PASS | 10.4K | 959.7K | 2.9K | 412 | 973.5K | $0.60 | 3.5m | 2.5 |
| 10 | PASS | 15.9K | 1.68M | 2.4K | 330 | 1.70M | $0.91 | 3.9m | 0.5 |
| 11 | PASS | 20.0K | 1.28M | 2.4K | 83 | 1.31M | $0.78 | 3.5m | 1.0 |
| 12 | PASS | 5.6K | 197.9K | 943 | 0 | 204.4K | $0.16 | 2.5m | 22.2 |
| 13 | PASS | 9.1K | 209.5K | 858 | 17 | 219.5K | $0.19 | 2.6m | 18.9 |
| 14 | PASS | 9.3K | 506.8K | 2.0K | 130 | 518.2K | $0.36 | 2.4m | 8.1 |
| 15 | PASS | 10.5K | 577.2K | 1.9K | 96 | 589.6K | $0.40 | 3.1m | 6.9 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 42.7K | 157.8K | 1.5K | 0 | 202.0K | $0.47 | 1.6m | 4.8 |
| 2 | PASS | 16.3K | 180.5K | 805 | 0 | 197.5K | $0.24 | 0.8m | 15.5 |
| 3 | PASS | 6.6K | 161.5K | 556 | 0 | 168.7K | $0.14 | 0.7m | 24.9 |
| 4 | PASS | 17.6K | 265.9K | 1.0K | 20 | 284.5K | $0.29 | 1.1m | 11.7 |
| 5 | FAIL | 6.7K | 299.8K | 1.1K | 79 | 307.6K | $0.22 | 1.3m | 16.5 |
| 6 | PASS | 16.4K | 493.3K | 1.3K | 0 | 511.1K | $0.38 | 1.4m | 7.4 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 15.9K | 332.4K | 787 | 159 | 349.3K | $0.30 | 1.2m | 11.2 |
| 9 | PASS | 9.5K | 595.6K | 1.2K | 0 | 606.3K | $0.36 | 0.9m | 8.2 |
| 10 | PASS | 4.5K | 432.9K | 720 | 0 | 438.1K | $0.24 | 0.8m | 15.2 |
| 11 | PASS | 3.4K | 377.0K | 717 | 0 | 381.1K | $0.21 | 0.9m | 17.7 |
| 12 | PASS | 10.6K | 749.8K | 2.1K | 130 | 762.7K | $0.48 | 2.2m | 4.6 |
| 13 | PASS | 8.5K | 751.9K | 1.1K | 317 | 761.9K | $0.43 | 1.6m | 5.9 |
| 14 | PASS | 9.3K | 928.5K | 1.6K | 150 | 939.6K | $0.52 | 1.3m | 3.7 |
| 15 | PASS | 3.9K | 763.3K | 1.1K | 0 | 768.3K | $0.39 | 1.0m | 7.3 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 117.3K | 2.60M | 9.2K | 1.1K | 2.73M | $2.41 | 12.4m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 90.5K | 3.03M | 10.4K | 1.4K | 3.13M | $2.42 | 19.7m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 50.6K | 575.1K | 3.9K | 298 | 630.0K | $0.81 | 3.8m | 0.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 152.7K | 3.81M | 15.1K | 5.0K | 3.98M | $3.57 | 17.5m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 165.0K | 4.96M | 16.5K | 3.5K | 5.14M | $4.12 | 18.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 57.1K | 1.79M | 7.3K | 608 | 1.85M | $1.49 | 12.0m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 154.6K | 5.17M | 21.2K | 2.5K | 5.35M | $4.27 | 22.6m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 66.8K | 2.33M | 13.0K | 1.3K | 2.41M | $2.05 | 11.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 45.2K | 801.9K | 6.1K | 457 | 853.7K | $0.95 | 5.3m | 0.4 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 98.6K | 1.02M | 7.6K | 817 | 1.12M | $1.54 | 6.3m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 57.6K | 1.74M | 9.7K | 592 | 1.81M | $1.58 | 9.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 81.3K | 1.86M | 8.1K | 959 | 1.95M | $1.76 | 8.0m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 95.7K | 3.03M | 10.1K | 885 | 3.14M | $2.42 | 11.3m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 13/14 turns | 312.3K | 13.37M | 35.0K | 2.9K | 13.72M | $9.41 | 51.2m | 3.2 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 115.9K | 6.04M | 15.5K | 897 | 6.18M | $4.03 | 22.6m | 13.6 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 51.3K | 541.8K | 2.7K | 330 | 596.2K | $0.76 | 5.3m | 1.1 |
| 2 | PASS | 16.3K | 880.5K | 2.4K | 62 | 899.3K | $0.58 | 3.8m | 2.7 |
| 3 | PASS | 10.2K | 513.0K | 1.5K | 82 | 524.8K | $0.35 | 1.9m | 8.7 |
| 4 | PASS | 19.0K | 1.76M | 3.3K | 980 | 1.78M | $1.03 | 5.3m | 0.3 |
| 5 | PASS | 15.3K | 1.70M | 2.7K | 324 | 1.72M | $0.92 | 3.2m | 0.5 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 51.5K | 1.45M | 5.0K | 135 | 1.51M | $1.21 | 5.7m | 0.1 |
| 8 | PASS | 41.6K | 473.0K | 2.1K | 126 | 516.8K | $0.61 | 2.6m | 2.3 |
| 9 | PASS | 12.9K | 694.0K | 2.9K | 105 | 709.9K | $0.50 | 3.3m | 4.0 |
| 10 | PASS | 11.3K | 949.6K | 2.2K | 82 | 963.2K | $0.56 | 3.2m | 3.0 |
| 11 | PASS | 9.4K | 915.7K | 1.8K | 72 | 927.0K | $0.52 | 2.9m | 3.7 |
| 12 | PASS | 7.3K | 502.3K | 1.0K | 0 | 510.7K | $0.30 | 2.8m | 11.0 |
| 13 | FAIL | 13.8K | 1.23M | 2.0K | 62 | 1.24M | $0.69 | 3.5m | 1.6 |
| 14 | PASS | 39.4K | 1.12M | 3.3K | 389 | 1.16M | $0.91 | 4.8m | 0.5 |
| 15 | PASS | 12.8K | 642.8K | 2.2K | 112 | 657.9K | $0.45 | 2.9m | 5.2 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 34.1K | 164.1K | 1.2K | 0 | 199.4K | $0.39 | 1.1m | 7.2 |
| 2 | PASS | 7.2K | 149.5K | 716 | 0 | 157.4K | $0.15 | 0.5m | 24.9 |
| 3 | PASS | 5.2K | 104.8K | 415 | 0 | 110.4K | $0.10 | 0.9m | 30.2 |
| 4 | PASS | 7.2K | 213.0K | 923 | 0 | 221.1K | $0.18 | 1.6m | 20.2 |
| 5 | FAIL | 4.1K | 432.0K | 1.4K | 63 | 437.6K | $0.26 | 1.6m | 13.3 |
| 6 | PASS | 6.7K | 378.5K | 1.3K | 0 | 386.5K | $0.26 | 1.4m | 13.8 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.9K | 493.4K | 1.2K | 103 | 502.7K | $0.32 | 1.6m | 10.3 |
| 9 | PASS | 7.6K | 555.8K | 1.2K | 0 | 564.6K | $0.33 | 1.0m | 9.5 |
| 10 | PASS | 2.9K | 371.1K | 785 | 0 | 374.7K | $0.20 | 0.9m | 18.1 |
| 11 | PASS | 3.6K | 464.3K | 916 | 0 | 468.8K | $0.25 | 1.2m | 14.1 |
| 12 | PASS | 8.5K | 589.6K | 1.7K | 86 | 599.9K | $0.38 | 1.9m | 7.5 |
| 13 | PASS | 7.9K | 756.1K | 1.3K | 562 | 765.9K | $0.44 | 5.2m | 5.4 |
| 14 | PASS | 9.8K | 824.3K | 1.4K | 83 | 835.5K | $0.47 | 2.5m | 4.7 |
| 15 | PASS | 3.1K | 548.0K | 1.0K | 0 | 552.1K | $0.29 | 1.2m | 11.8 |

## Validation and retries

The 31 negative validations are retained. Counts are failed item-rounds across both clients, not individual assertions.

| Case / turn | Count | Why it counts |
|---|---:|---|
| Vue select sync | 10 | Upstream tests observe incorrect selection after dynamic bindings or child option updates. These behaviors are explicit in the instruction. |
| Vue transition slots | 4 | KeepAlive root switches or active fallback transitions had incorrect DOM/hook ordering. The instruction covers out-in/in-out ordering, child roots and active fallbacks. |
| Polars SQL aggregate groups | 7 | Protected SQL/group tests failed stated constant, empty-input, filter, type or per-row semantics. The round-4 integer-literal SUM overflow was in the implementation, not a host kill. |
| DuckDB optimizer, turn 13 | 1 | Octomind r5 failed `pushdown_extract_reapplied.test:17` with an internal DuckDB assertion. The instruction specifically requires preserving an already-pushed extraction through repeated pruning. |
| ESLint, turn 5 | 9 | The failing invalid cases offered suggestions instead of applying the established same-type-literal autofix. See the visible convention below. |

**ESLint fairness decision.** The instruction names smart mode; it does not explicitly ask for default-mode autofix. But the pre-change [rule documentation](https://github.com/eslint/eslint/blob/75ec753226010867270787b412f3dae412e421e6%5E/docs/src/rules/eqeqeq.md) says same-type literal operands qualify for autofix. The visible tests already require a direct fix for same-type string literals in default mode, and the visible rule uses the same literal classifier for reporting/fixing and smart-mode exemption. Classifying static templates as literal strings therefore has a public, pre-existing consequence; this is not a requirement to copy the gold patch. All nine misses were the two default-mode comparisons; they are retained on the visible-convention ground. No prompt, tests, or denominator changed.

**One excluded infrastructure attempt.** On Dec 1 at 03:38:48 UTC, round-3 Octomind ESLint could not apply gold source for unscored turn 7. The driver retried only Octomind in the same round at 03:40:48; the replacement completed at 04:03:25. Only its final record (`20261201-034050`) counts. For this item, summed agent time was **15.39 min** for the unpaired replacement and **8.02 min** for the original Codex run; these are not a time-ratio pair.
