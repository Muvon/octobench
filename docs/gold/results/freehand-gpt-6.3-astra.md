# GOLD rounds — freehand gpt-6.3-astra

_Generated 2026-12-27 10:39Z by `scripts/gold_rounds_report.py`; do not hand-edit._
Rounds recorded: 5. The protocol aggregate is published in
[BENCHMARK.md](../../../BENCHMARK.md) (GOLD section).

Total tokens = fresh input + cache read + output (+ reasoning only where a client
reports it separately; Codex output already includes reasoning). Agent time excludes
setup, validation and judging. Unscored long-run turns are excluded from every sum.
Eff. score is the mean harness efficiency score (0-100, compute_efficiency_score:
exponential decay of agent time and cost); it is diagnostic and absolute.
Missing evidence is UNKNOWN, never zero.

## Per round

| Round | One-shots passed | Sequence turns passed | Unscored turns | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 10/13 | 28/28 | 2 | 2.40M | 59.23M | 247.7K | 36.2K | 61.90M | $54.21 | 166.7m | 10.1 |
| r2 | 12/13 | 28/28 | 2 | 2.38M | 57.87M | 247.4K | 39.0K | 60.54M | $53.66 | 165.6m | 10.4 |
| r3 | 10/13 | 28/28 | 2 | 2.31M | 63.37M | 252.3K | 36.0K | 65.97M | $55.36 | 173.2m | 9.9 |
| r4 | 10/13 | 28/28 | 2 | 2.51M | 64.08M | 260.1K | 41.1K | 66.89M | $57.74 | 176.6m | 9.9 |
| r5 | 12/13 | 28/28 | 2 | 2.62M | 65.00M | 253.0K | 41.1K | 67.91M | $58.71 | 170.2m | 9.7 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 5/5 rounds | 3.95M | $4.53 | 14.0m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 3.39M | $2.95 | 10.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 347.7K | $0.57 | 3.0m | 3.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 4.18M | $5.18 | 17.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 2/5 rounds | 4.70M | $5.46 | 15.8m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 2.99M | $2.52 | 8.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 2/5 rounds | 4.76M | $5.30 | 16.5m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 2.25M | $2.24 | 8.0m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 918.3K | $1.19 | 4.9m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 941.6K | $1.21 | 4.4m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 1.95M | $2.00 | 8.5m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 1.96M | $1.94 | 6.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 1.11M | $1.38 | 4.9m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 70/70 turns | 29.88M | $16.76 | 38.0m | 1.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 70/70 turns | 2.16M | $2.13 | 8.3m | 27.7 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 201.1K | 3.28M | 18.3K | 1.8K | 3.50M | $3.72 | 13.0m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 162.3K | 2.70M | 12.9K | 1.4K | 2.88M | $2.95 | 9.4m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 40.9K | 395.7K | 4.4K | 598 | 441.5K | $0.68 | 3.3m | 1.6 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 352.4K | 3.59M | 24.2K | 7.6K | 3.97M | $5.53 | 17.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 329.4K | 3.60M | 24.9K | 3.6K | 3.96M | $5.21 | 16.1m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 104.1K | 2.87M | 11.0K | 2.5K | 2.99M | $2.52 | 8.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 308.1K | 3.17M | 28.5K | 2.6K | 3.51M | $4.98 | 14.7m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 107.4K | 2.39M | 15.2K | 1.8K | 2.51M | $2.49 | 8.0m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 55.8K | 677.7K | 7.4K | 499 | 741.3K | $1.03 | 6.6m | 0.3 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 60.5K | 872.6K | 7.8K | 674 | 941.6K | $1.17 | 4.3m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 79.1K | 1.78M | 14.5K | 1.3K | 1.88M | $1.98 | 9.2m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 84.4K | 1.43M | 11.0K | 1.1K | 1.53M | $1.73 | 5.8m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 73.1K | 1.05M | 9.2K | 461 | 1.13M | $1.39 | 4.7m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 349.3K | 29.48M | 44.3K | 9.9K | 29.88M | $16.76 | 37.8m | 1.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 87.2K | 1.94M | 14.2K | 398 | 2.05M | $2.06 | 7.8m | 27.9 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 36.1K | 321.0K | 3.1K | 713 | 361.0K | $0.57 | 2.9m | 2.9 |
| 2 | PASS | 19.5K | 428.3K | 2.2K | 178 | 450.2K | $0.42 | 2.8m | 6.0 |
| 3 | PASS | 14.6K | 489.7K | 1.9K | 182 | 506.4K | $0.40 | 1.8m | 6.8 |
| 4 | PASS | 33.6K | 1.39M | 3.5K | 880 | 1.43M | $1.00 | 2.6m | 0.3 |
| 5 | PASS | 16.4K | 1.05M | 2.1K | 179 | 1.07M | $0.64 | 1.6m | 2.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 84.5K | 6.06M | 10.7K | 2.6K | 6.16M | $3.63 | 8.2m | 0.0 |
| 8 | PASS | 17.6K | 1.54M | 2.2K | 362 | 1.56M | $0.86 | 1.9m | 0.7 |
| 9 | PASS | 23.0K | 2.07M | 3.7K | 1.3K | 2.10M | $1.21 | 3.3m | 0.1 |
| 10 | PASS | 13.4K | 1.82M | 1.7K | 209 | 1.83M | $0.91 | 1.6m | 0.5 |
| 11 | PASS | 15.7K | 2.55M | 2.0K | 216 | 2.57M | $1.24 | 1.6m | 0.1 |
| 12 | PASS | 7.9K | 1.33M | 1.4K | 115 | 1.34M | $0.65 | 1.2m | 1.9 |
| 13 | PASS | 17.3K | 2.33M | 2.6K | 198 | 2.35M | $1.18 | 2.2m | 0.1 |
| 14 | PASS | 37.2K | 5.38M | 4.8K | 2.4K | 5.42M | $2.74 | 3.9m | 0.0 |
| 15 | PASS | 12.6K | 2.74M | 2.3K | 395 | 2.75M | $1.31 | 2.2m | 0.1 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 6.6K | 9.6K | 833 | 0 | 17.0K | $0.09 | 0.5m | 33.0 |
| 2 | PASS | 3.6K | 15.8K | 434 | 0 | 19.8K | $0.05 | 0.3m | 43.6 |
| 3 | PASS | 3.8K | 23.9K | 410 | 0 | 28.1K | $0.06 | 0.3m | 42.0 |
| 4 | PASS | 4.4K | 44.2K | 572 | 0 | 49.3K | $0.08 | 0.4m | 37.1 |
| 5 | PASS | 4.4K | 56.6K | 1.0K | 10 | 62.0K | $0.10 | 0.5m | 31.7 |
| 6 | PASS | 5.4K | 70.6K | 823 | 8 | 76.9K | $0.10 | 0.5m | 31.0 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 8.8K | 165.6K | 1.1K | 97 | 175.6K | $0.19 | 0.7m | 20.0 |
| 9 | PASS | 8.7K | 181.0K | 1.1K | 0 | 190.7K | $0.18 | 0.6m | 20.5 |
| 10 | PASS | 2.9K | 102.2K | 559 | 0 | 105.6K | $0.09 | 0.4m | 35.9 |
| 11 | PASS | 3.6K | 144.1K | 707 | 0 | 148.4K | $0.11 | 0.4m | 30.4 |
| 12 | PASS | 15.7K | 309.7K | 2.7K | 124 | 328.2K | $0.36 | 1.3m | 8.2 |
| 13 | PASS | 6.6K | 266.9K | 1.2K | 95 | 274.8K | $0.21 | 0.6m | 17.7 |
| 14 | PASS | 10.1K | 360.0K | 2.0K | 64 | 372.2K | $0.31 | 0.9m | 10.8 |
| 15 | PASS | 2.7K | 193.9K | 788 | 0 | 197.4K | $0.13 | 0.4m | 28.4 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 391.1K | 4.41M | 26.5K | 5.9K | 4.83M | $6.19 | 18.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 235.6K | 3.40M | 16.2K | 2.2K | 3.65M | $3.98 | 13.9m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 35.4K | 308.3K | 3.8K | 358 | 347.9K | $0.57 | 2.8m | 2.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 276.1K | 3.74M | 22.0K | 7.2K | 4.05M | $4.87 | 15.4m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 251.6K | 4.42M | 21.0K | 2.8K | 4.70M | $4.73 | 12.2m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 84.2K | 1.79M | 8.5K | 1.3K | 1.89M | $1.78 | 6.0m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 252.6K | 6.58M | 30.1K | 4.9K | 6.87M | $6.06 | 16.5m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 96.2K | 2.14M | 13.7K | 1.8K | 2.25M | $2.24 | 8.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 61.6K | 1.03M | 8.7K | 999 | 1.11M | $1.30 | 5.2m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 83.3K | 1.59M | 10.8K | 2.7K | 1.69M | $1.84 | 6.5m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 78.0K | 1.86M | 14.4K | 1.5K | 1.95M | $2.00 | 8.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 92.9K | 2.30M | 10.3K | 1.3K | 2.40M | $2.13 | 6.9m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 72.7K | 1.03M | 9.0K | 391 | 1.11M | $1.37 | 4.9m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 289.1K | 21.49M | 38.3K | 5.4K | 21.82M | $12.66 | 32.6m | 1.6 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 81.2K | 1.78M | 14.0K | 329 | 1.88M | $1.93 | 7.9m | 28.6 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 36.2K | 341.5K | 2.9K | 661 | 381.3K | $0.57 | 3.2m | 2.9 |
| 2 | PASS | 24.4K | 632.1K | 3.0K | 209 | 659.7K | $0.58 | 3.2m | 2.8 |
| 3 | PASS | 14.2K | 590.4K | 2.0K | 156 | 606.8K | $0.44 | 1.4m | 5.6 |
| 4 | PASS | 26.9K | 1.27M | 3.2K | 523 | 1.30M | $0.87 | 2.2m | 0.6 |
| 5 | PASS | 15.4K | 1.11M | 2.1K | 208 | 1.13M | $0.66 | 1.5m | 1.8 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 48.8K | 2.75M | 6.2K | 934 | 2.81M | $1.77 | 4.6m | 0.0 |
| 8 | PASS | 16.8K | 1.39M | 2.2K | 294 | 1.41M | $0.79 | 1.5m | 1.0 |
| 9 | PASS | 18.9K | 1.68M | 3.4K | 783 | 1.71M | $0.99 | 2.8m | 0.3 |
| 10 | PASS | 13.5K | 1.48M | 1.8K | 123 | 1.50M | $0.78 | 1.3m | 1.0 |
| 11 | PASS | 10.0K | 1.56M | 1.6K | 152 | 1.57M | $0.78 | 1.5m | 1.0 |
| 12 | PASS | 7.0K | 1.08M | 1.2K | 49 | 1.09M | $0.54 | 1.2m | 3.4 |
| 13 | PASS | 12.0K | 1.50M | 1.9K | 108 | 1.51M | $0.77 | 2.3m | 1.0 |
| 14 | PASS | 34.4K | 4.55M | 4.8K | 972 | 4.59M | $2.32 | 3.5m | 0.0 |
| 15 | PASS | 10.6K | 1.56M | 2.0K | 234 | 1.57M | $0.80 | 2.3m | 0.9 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.9K | 6.3K | 763 | 0 | 12.9K | $0.08 | 0.4m | 35.7 |
| 2 | PASS | 3.6K | 14.4K | 519 | 0 | 18.5K | $0.06 | 0.3m | 41.7 |
| 3 | PASS | 4.0K | 31.1K | 500 | 0 | 35.5K | $0.06 | 0.3m | 39.9 |
| 4 | PASS | 3.3K | 30.2K | 508 | 0 | 34.0K | $0.06 | 0.3m | 42.7 |
| 5 | PASS | 4.2K | 50.8K | 1.1K | 22 | 56.1K | $0.10 | 0.6m | 31.4 |
| 6 | PASS | 5.1K | 64.1K | 830 | 8 | 70.0K | $0.10 | 0.5m | 31.9 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 8.7K | 153.8K | 1.0K | 52 | 163.6K | $0.17 | 0.8m | 21.1 |
| 9 | PASS | 7.7K | 164.6K | 1.0K | 0 | 173.3K | $0.17 | 0.6m | 22.2 |
| 10 | PASS | 3.4K | 125.1K | 580 | 0 | 129.0K | $0.10 | 0.4m | 33.3 |
| 11 | PASS | 3.5K | 132.5K | 698 | 0 | 136.7K | $0.11 | 0.4m | 30.9 |
| 12 | PASS | 12.0K | 274.2K | 2.2K | 75 | 288.5K | $0.30 | 1.1m | 11.3 |
| 13 | PASS | 7.1K | 234.7K | 1.2K | 58 | 243.1K | $0.20 | 0.7m | 18.6 |
| 14 | PASS | 10.1K | 323.5K | 2.3K | 105 | 336.0K | $0.31 | 1.1m | 10.8 |
| 15 | PASS | 2.7K | 175.1K | 768 | 9 | 178.6K | $0.12 | 0.4m | 29.3 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 264.9K | 3.66M | 22.1K | 2.7K | 3.95M | $4.57 | 14.0m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 114.4K | 3.26M | 11.5K | 1.4K | 3.39M | $2.74 | 10.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 32.1K | 310.7K | 4.4K | 521 | 347.7K | $0.58 | 3.7m | 2.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 292.9K | 3.85M | 25.0K | 7.4K | 4.18M | $5.18 | 18.2m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 353.3K | 3.88M | 26.6K | 3.4K | 4.26M | $5.58 | 15.8m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 97.8K | 2.19M | 9.3K | 1.7K | 2.30M | $2.10 | 6.3m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 237.5K | 4.70M | 26.0K | 2.9K | 4.97M | $4.94 | 17.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 100.2K | 1.94M | 14.1K | 2.0K | 2.06M | $2.22 | 7.7m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 60.1K | 849.0K | 8.4K | 763 | 918.3K | $1.19 | 4.9m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 62.9K | 868.7K | 8.1K | 913 | 940.6K | $1.21 | 4.4m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 98.4K | 2.56M | 17.2K | 2.3K | 2.67M | $2.59 | 11.9m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 94.4K | 2.02M | 10.2K | 1.1K | 2.13M | $2.01 | 6.6m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 72.4K | 1.08M | 9.4K | 592 | 1.16M | $1.41 | 5.6m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 339.8K | 30.12M | 45.7K | 7.8K | 30.51M | $16.90 | 38.0m | 0.8 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 87.8K | 2.09M | 14.4K | 423 | 2.19M | $2.13 | 8.3m | 28.0 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 37.9K | 434.5K | 3.5K | 822 | 476.8K | $0.65 | 3.6m | 1.9 |
| 2 | PASS | 28.2K | 740.1K | 3.4K | 322 | 772.1K | $0.67 | 3.5m | 1.7 |
| 3 | PASS | 17.9K | 934.4K | 2.9K | 290 | 955.6K | $0.65 | 2.0m | 2.0 |
| 4 | PASS | 31.0K | 1.24M | 3.3K | 589 | 1.28M | $0.90 | 2.1m | 0.6 |
| 5 | PASS | 18.0K | 1.25M | 2.5K | 343 | 1.27M | $0.76 | 1.7m | 1.1 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 64.6K | 4.32M | 7.6K | 1.5K | 4.39M | $2.61 | 5.7m | 0.0 |
| 8 | PASS | 16.0K | 1.79M | 2.5K | 335 | 1.81M | $0.96 | 2.4m | 0.4 |
| 9 | PASS | 23.8K | 2.51M | 4.4K | 991 | 2.54M | $1.41 | 3.3m | 0.0 |
| 10 | PASS | 14.3K | 1.93M | 1.9K | 130 | 1.94M | $0.97 | 1.8m | 0.4 |
| 11 | PASS | 9.8K | 1.81M | 1.7K | 119 | 1.83M | $0.88 | 1.8m | 0.6 |
| 12 | PASS | 6.2K | 1.24M | 1.2K | 77 | 1.25M | $0.60 | 1.5m | 2.5 |
| 13 | PASS | 18.6K | 2.83M | 2.8K | 250 | 2.85M | $1.40 | 2.2m | 0.1 |
| 14 | PASS | 40.2K | 6.49M | 5.3K | 1.5K | 6.53M | $3.19 | 4.1m | 0.0 |
| 15 | PASS | 13.2K | 2.60M | 2.6K | 516 | 2.62M | $1.27 | 2.2m | 0.1 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 7.5K | 14.6K | 881 | 0 | 23.0K | $0.10 | 0.5m | 31.2 |
| 2 | PASS | 4.0K | 17.3K | 501 | 0 | 21.8K | $0.06 | 0.3m | 42.1 |
| 3 | PASS | 3.4K | 26.3K | 409 | 0 | 30.1K | $0.05 | 0.3m | 44.3 |
| 4 | PASS | 3.7K | 45.5K | 561 | 0 | 49.8K | $0.07 | 0.4m | 38.1 |
| 5 | PASS | 4.9K | 70.2K | 932 | 32 | 76.1K | $0.11 | 0.5m | 30.3 |
| 6 | PASS | 4.0K | 67.8K | 845 | 9 | 72.6K | $0.09 | 0.4m | 33.1 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 9.2K | 156.8K | 1.0K | 96 | 167.1K | $0.18 | 0.7m | 20.4 |
| 9 | PASS | 7.7K | 141.5K | 939 | 0 | 150.1K | $0.16 | 0.5m | 23.9 |
| 10 | PASS | 2.8K | 96.7K | 539 | 0 | 100.0K | $0.08 | 0.3m | 37.5 |
| 11 | PASS | 3.2K | 136.6K | 658 | 0 | 140.4K | $0.11 | 0.4m | 32.0 |
| 12 | PASS | 15.4K | 415.1K | 2.8K | 102 | 433.4K | $0.40 | 1.5m | 6.6 |
| 13 | PASS | 8.5K | 302.8K | 1.4K | 63 | 312.7K | $0.25 | 0.8m | 14.7 |
| 14 | PASS | 11.1K | 408.0K | 2.3K | 113 | 421.5K | $0.35 | 1.2m | 8.8 |
| 15 | PASS | 2.6K | 189.3K | 714 | 8 | 192.7K | $0.13 | 0.4m | 29.4 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 266.4K | 3.69M | 21.3K | 1.9K | 3.98M | $4.53 | 14.6m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 177.1K | 3.54M | 15.4K | 1.9K | 3.74M | $3.53 | 12.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 33.1K | 285.9K | 4.3K | 375 | 323.8K | $0.57 | 3.0m | 2.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 321.2K | 4.72M | 25.8K | 9.5K | 5.08M | $5.87 | 17.9m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 312.9K | 4.42M | 25.8K | 3.9K | 4.76M | $5.46 | 15.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 122.0K | 3.99M | 13.7K | 4.6K | 4.13M | $3.30 | 10.1m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 294.7K | 4.44M | 26.9K | 2.4K | 4.76M | $5.30 | 16.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 110.5K | 2.49M | 16.0K | 1.5K | 2.61M | $2.58 | 8.3m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 61.6K | 1.06M | 7.9K | 706 | 1.13M | $1.26 | 4.9m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 67.0K | 1.11M | 8.7K | 1.1K | 1.19M | $1.37 | 6.0m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 80.6K | 1.90M | 14.4K | 1.1K | 1.99M | $2.02 | 8.5m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 86.7K | 1.54M | 10.4K | 1.1K | 1.64M | $1.77 | 6.0m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 69.0K | 957.9K | 9.0K | 374 | 1.04M | $1.31 | 4.7m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 416.4K | 27.88M | 45.9K | 9.9K | 28.36M | $16.71 | 39.3m | 1.4 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 89.0K | 2.05M | 14.8K | 476 | 2.16M | $2.14 | 8.8m | 27.3 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 32.9K | 314.3K | 3.3K | 405 | 350.8K | $0.54 | 3.6m | 3.4 |
| 2 | PASS | 25.7K | 649.3K | 3.3K | 220 | 678.4K | $0.61 | 3.4m | 2.4 |
| 3 | PASS | 15.3K | 508.8K | 2.1K | 261 | 526.4K | $0.42 | 1.8m | 6.2 |
| 4 | PASS | 31.6K | 1.34M | 3.5K | 503 | 1.37M | $0.95 | 2.6m | 0.4 |
| 5 | PASS | 13.3K | 866.5K | 2.1K | 209 | 882.2K | $0.55 | 1.7m | 3.2 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 79.4K | 5.64M | 10.1K | 2.4K | 5.74M | $3.40 | 7.6m | 0.0 |
| 8 | PASS | 16.6K | 1.47M | 2.1K | 432 | 1.49M | $0.82 | 1.8m | 0.8 |
| 9 | PASS | 25.8K | 2.37M | 4.0K | 1.2K | 2.40M | $1.36 | 3.5m | 0.1 |
| 10 | PASS | 15.5K | 1.97M | 1.9K | 315 | 1.99M | $1.00 | 1.2m | 0.3 |
| 11 | PASS | 14.9K | 2.29M | 2.1K | 208 | 2.31M | $1.13 | 1.7m | 0.2 |
| 12 | PASS | 8.0K | 1.30M | 1.3K | 137 | 1.31M | $0.64 | 1.3m | 2.0 |
| 13 | PASS | 15.7K | 2.50M | 2.6K | 343 | 2.51M | $1.24 | 2.7m | 0.1 |
| 14 | PASS | 40.0K | 5.51M | 5.1K | 3.1K | 5.56M | $2.85 | 4.1m | 0.0 |
| 15 | PASS | 81.7K | 1.16M | 2.3K | 145 | 1.24M | $1.21 | 2.3m | 0.1 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.9K | 6.5K | 751 | 0 | 13.1K | $0.08 | 0.5m | 35.2 |
| 2 | PASS | 3.6K | 14.8K | 545 | 0 | 18.9K | $0.06 | 0.3m | 42.7 |
| 3 | PASS | 4.0K | 23.2K | 440 | 0 | 27.6K | $0.06 | 0.3m | 43.2 |
| 4 | PASS | 3.6K | 31.8K | 522 | 0 | 35.9K | $0.06 | 0.4m | 39.9 |
| 5 | PASS | 6.0K | 84.6K | 1.3K | 27 | 92.0K | $0.13 | 0.8m | 25.7 |
| 6 | PASS | 5.4K | 90.6K | 953 | 0 | 96.9K | $0.12 | 0.7m | 28.1 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 9.3K | 168.0K | 1.1K | 79 | 178.4K | $0.19 | 0.8m | 19.6 |
| 9 | PASS | 8.3K | 149.9K | 1.1K | 0 | 159.3K | $0.17 | 0.6m | 22.0 |
| 10 | PASS | 2.9K | 103.3K | 525 | 0 | 106.7K | $0.09 | 0.4m | 35.9 |
| 11 | PASS | 3.4K | 145.7K | 637 | 0 | 149.7K | $0.11 | 0.4m | 30.6 |
| 12 | PASS | 14.1K | 350.1K | 2.6K | 141 | 367.0K | $0.36 | 1.4m | 8.2 |
| 13 | PASS | 8.2K | 261.4K | 1.4K | 134 | 271.2K | $0.23 | 0.8m | 15.8 |
| 14 | PASS | 11.4K | 425.1K | 2.1K | 86 | 438.7K | $0.35 | 1.2m | 8.8 |
| 15 | PASS | 2.9K | 196.3K | 858 | 9 | 200.1K | $0.14 | 0.4m | 27.1 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 248.3K | 3.00M | 18.3K | 2.1K | 3.27M | $4.00 | 12.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 100.0K | 2.80M | 12.3K | 3.1K | 2.92M | $2.54 | 8.6m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 25.6K | 133.8K | 2.2K | 163 | 161.7K | $0.35 | 1.6m | 8.5 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 289.8K | 4.20M | 21.8K | 6.6K | 4.52M | $5.13 | 15.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 637.7K | 6.57M | 33.9K | 5.0K | 7.25M | $9.29 | 20.6m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 135.8K | 4.54M | 13.0K | 3.5K | 4.69M | $3.57 | 9.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 292.9K | 4.20M | 29.6K | 3.4K | 4.52M | $5.34 | 17.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 95.3K | 2.13M | 14.1K | 1.6K | 2.24M | $2.24 | 7.9m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 55.4K | 590.6K | 6.9K | 500 | 653.4K | $0.98 | 3.7m | 0.4 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 59.1K | 787.1K | 7.2K | 656 | 854.0K | $1.10 | 4.3m | 0.2 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 70.3K | 1.40M | 12.4K | 833 | 1.48M | $1.65 | 8.4m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 89.2K | 1.86M | 10.9K | 1.2K | 1.96M | $1.94 | 6.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 74.5K | 984.0K | 9.3K | 583 | 1.07M | $1.38 | 5.4m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 351.7K | 29.53M | 46.0K | 11.5K | 29.94M | $16.93 | 39.9m | 0.9 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 92.9K | 2.27M | 15.0K | 431 | 2.38M | $2.27 | 8.4m | 26.8 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 33.2K | 289.7K | 3.1K | 542 | 326.5K | $0.53 | 2.7m | 3.6 |
| 2 | PASS | 32.8K | 933.6K | 4.5K | 212 | 971.2K | $0.83 | 4.3m | 0.8 |
| 3 | PASS | 17.5K | 871.2K | 2.5K | 166 | 891.4K | $0.60 | 2.0m | 2.5 |
| 4 | PASS | 36.4K | 1.66M | 4.3K | 876 | 1.70M | $1.16 | 3.3m | 0.1 |
| 5 | PASS | 15.7K | 1.20M | 2.4K | 300 | 1.22M | $0.72 | 2.1m | 1.4 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 72.2K | 4.84M | 8.2K | 2.8K | 4.92M | $2.95 | 6.9m | 0.0 |
| 8 | PASS | 17.6K | 1.75M | 2.3K | 451 | 1.77M | $0.95 | 1.9m | 0.4 |
| 9 | PASS | 24.0K | 2.12M | 3.8K | 1.8K | 2.15M | $1.26 | 3.4m | 0.1 |
| 10 | PASS | 15.1K | 2.29M | 1.9K | 187 | 2.31M | $1.12 | 1.5m | 0.2 |
| 11 | PASS | 12.4K | 1.96M | 1.9K | 307 | 1.97M | $0.97 | 1.8m | 0.4 |
| 12 | PASS | 6.0K | 1.12M | 1.1K | 68 | 1.13M | $0.54 | 1.2m | 3.3 |
| 13 | PASS | 18.1K | 2.58M | 2.7K | 273 | 2.60M | $1.30 | 2.5m | 0.1 |
| 14 | PASS | 40.0K | 5.70M | 5.0K | 2.7K | 5.74M | $2.91 | 3.8m | 0.0 |
| 15 | PASS | 10.7K | 2.22M | 2.1K | 856 | 2.24M | $1.09 | 2.4m | 0.2 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.8K | 6.3K | 707 | 0 | 12.7K | $0.08 | 0.4m | 36.0 |
| 2 | PASS | 4.2K | 20.9K | 592 | 0 | 25.7K | $0.07 | 0.4m | 39.6 |
| 3 | PASS | 4.0K | 23.5K | 432 | 0 | 27.9K | $0.06 | 0.3m | 44.2 |
| 4 | PASS | 4.5K | 44.3K | 569 | 0 | 49.4K | $0.08 | 0.3m | 38.2 |
| 5 | PASS | 4.5K | 56.5K | 1.1K | 9 | 62.2K | $0.10 | 0.6m | 30.4 |
| 6 | PASS | 4.9K | 70.6K | 883 | 9 | 76.4K | $0.10 | 0.5m | 31.5 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 9.9K | 193.2K | 1.1K | 120 | 204.3K | $0.21 | 0.8m | 18.0 |
| 9 | PASS | 8.6K | 182.7K | 1.1K | 0 | 192.4K | $0.19 | 0.6m | 20.2 |
| 10 | PASS | 4.7K | 104.5K | 575 | 10 | 109.8K | $0.10 | 0.4m | 33.5 |
| 11 | PASS | 3.3K | 152.1K | 719 | 0 | 156.2K | $0.12 | 0.5m | 29.4 |
| 12 | PASS | 15.4K | 368.5K | 2.3K | 97 | 386.3K | $0.37 | 1.2m | 7.9 |
| 13 | PASS | 8.6K | 333.3K | 1.7K | 74 | 343.7K | $0.27 | 0.9m | 12.9 |
| 14 | PASS | 11.9K | 511.0K | 2.3K | 106 | 525.2K | $0.39 | 1.2m | 7.0 |
| 15 | PASS | 2.7K | 205.0K | 864 | 6 | 208.6K | $0.14 | 0.4m | 26.8 |
