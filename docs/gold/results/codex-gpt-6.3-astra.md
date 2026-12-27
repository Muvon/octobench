# GOLD rounds — codex gpt-6.3-astra

_Generated 2026-12-27 04:38Z by `scripts/gold_rounds_report.py`; do not hand-edit._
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
| r1 | 11/13 | 28/28 | 2 | 1.81M | 103.08M | 277.3K | 37.9K | 105.16M | $66.78 | 181.6m | 7.9 |
| r2 | 10/13 | 28/28 | 2 | 1.87M | 109.40M | 293.5K | 47.8K | 111.56M | $70.45 | 180.1m | 8.4 |
| r3 | 12/13 | 28/28 | 2 | 1.96M | 120.03M | 308.0K | 44.3K | 122.29M | $75.98 | 191.0m | 7.9 |
| r4 | 10/13 | 28/28 | 2 | 1.92M | 112.04M | 295.6K | 44.6K | 114.26M | $71.98 | 197.9m | 8.6 |
| r5 | 10/13 | 28/28 | 2 | 1.79M | 98.66M | 267.7K | 36.3K | 100.73M | $64.53 | 165.6m | 8.7 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 4/5 rounds | 8.21M | $5.21 | 13.1m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 6.58M | $4.17 | 21.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 601.6K | $0.68 | 2.5m | 2.4 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 8.35M | $5.43 | 13.7m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 2/5 rounds | 15.78M | $9.12 | 17.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 5.26M | $3.50 | 8.6m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 2/5 rounds | 9.88M | $6.25 | 13.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 3.00M | $2.51 | 7.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 1.79M | $1.59 | 4.9m | 0.0 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 2.09M | $1.80 | 6.0m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 3.58M | $2.70 | 9.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 2.13M | $1.80 | 5.4m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 2.03M | $1.85 | 5.5m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 70/70 turns | 34.07M | $18.52 | 42.8m | 2.0 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 70/70 turns | 3.87M | $2.86 | 9.5m | 22.2 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 128.4K | 6.69M | 16.4K | 1.9K | 6.84M | $4.36 | 11.3m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 114.9K | 7.33M | 15.6K | 1.8K | 7.46M | $4.48 | 21.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 35.9K | 561.9K | 3.8K | 414 | 601.6K | $0.66 | 2.4m | 1.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 144.8K | 7.19M | 21.8K | 5.4K | 7.35M | $4.91 | 11.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 194.0K | 12.20M | 28.0K | 6.9K | 12.43M | $7.55 | 15.2m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 109.0K | 5.16M | 14.0K | 2.0K | 5.29M | $3.50 | 8.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 173.5K | 9.28M | 28.8K | 3.6K | 9.48M | $6.25 | 13.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 96.6K | 2.89M | 14.5K | 1.1K | 3.00M | $2.51 | 6.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 53.8K | 1.10M | 7.9K | 505 | 1.16M | $1.19 | 3.7m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 61.3K | 1.23M | 9.5K | 664 | 1.30M | $1.36 | 4.4m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 88.2K | 4.42M | 18.7K | 2.0K | 4.53M | $3.22 | 11.2m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 73.9K | 1.89M | 8.9K | 698 | 1.98M | $1.70 | 4.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 71.6K | 1.80M | 10.0K | 494 | 1.88M | $1.69 | 5.0m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 372.1K | 37.55M | 63.5K | 9.6K | 37.99M | $20.54 | 50.8m | 1.6 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 89.5K | 3.77M | 15.9K | 571 | 3.87M | $2.86 | 10.9m | 21.4 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 37.5K | 779.6K | 3.8K | 567 | 820.9K | $0.77 | 3.6m | 1.1 |
| 2 | PASS | 30.6K | 1.83M | 5.1K | 341 | 1.87M | $1.18 | 4.3m | 0.1 |
| 3 | PASS | 13.0K | 1.34M | 2.9K | 287 | 1.35M | $0.75 | 1.9m | 1.2 |
| 4 | PASS | 29.7K | 2.02M | 4.7K | 706 | 2.06M | $1.23 | 2.5m | 0.1 |
| 5 | PASS | 15.7K | 1.76M | 2.5K | 264 | 1.78M | $0.93 | 1.8m | 0.5 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 87.2K | 11.72M | 14.8K | 3.3K | 11.82M | $5.98 | 10.9m | 0.0 |
| 8 | PASS | 18.4K | 3.33M | 3.1K | 543 | 3.35M | $1.60 | 2.3m | 0.0 |
| 9 | PASS | 30.8K | 5.96M | 7.0K | 1.8K | 6.00M | $2.91 | 5.1m | 0.0 |
| 10 | PASS | 31.7K | 1.77M | 3.2K | 209 | 1.81M | $1.09 | 3.0m | 0.2 |
| 11 | PASS | 8.4K | 492.9K | 2.1K | 117 | 503.3K | $0.35 | 1.9m | 8.8 |
| 12 | PASS | 8.5K | 625.7K | 1.8K | 81 | 636.0K | $0.39 | 2.3m | 7.1 |
| 13 | PASS | 13.1K | 892.9K | 2.8K | 178 | 908.8K | $0.57 | 2.4m | 2.8 |
| 14 | PASS | 33.4K | 2.73M | 6.5K | 1.0K | 2.77M | $1.62 | 4.5m | 0.0 |
| 15 | PASS | 14.2K | 2.30M | 3.3K | 235 | 2.31M | $1.16 | 4.2m | 0.1 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.3K | 54.6K | 862 | 10 | 70.7K | $0.18 | 0.9m | 20.5 |
| 2 | PASS | 3.4K | 66.1K | 505 | 0 | 70.0K | $0.07 | 0.6m | 35.1 |
| 3 | PASS | 3.4K | 80.7K | 436 | 0 | 84.5K | $0.08 | 0.5m | 35.2 |
| 4 | PASS | 2.6K | 116.2K | 606 | 0 | 119.5K | $0.09 | 0.6m | 32.3 |
| 5 | PASS | 3.1K | 156.3K | 1.0K | 25 | 160.4K | $0.13 | 0.7m | 26.6 |
| 6 | PASS | 4.2K | 148.8K | 818 | 8 | 153.8K | $0.13 | 0.6m | 27.2 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.9K | 328.7K | 1.7K | 105 | 338.2K | $0.26 | 1.1m | 13.5 |
| 9 | PASS | 6.2K | 257.5K | 938 | 23 | 264.7K | $0.19 | 0.7m | 19.6 |
| 10 | PASS | 4.0K | 240.0K | 655 | 15 | 244.6K | $0.15 | 0.6m | 23.9 |
| 11 | PASS | 2.2K | 254.0K | 665 | 0 | 256.9K | $0.15 | 0.5m | 25.6 |
| 12 | PASS | 17.4K | 542.5K | 3.1K | 151 | 563.0K | $0.48 | 1.6m | 4.6 |
| 13 | PASS | 8.3K | 589.8K | 1.8K | 118 | 599.9K | $0.38 | 1.0m | 7.7 |
| 14 | PASS | 9.6K | 577.6K | 2.0K | 109 | 589.2K | $0.39 | 1.1m | 7.2 |
| 15 | PASS | 1.9K | 352.3K | 820 | 7 | 355.1K | $0.19 | 0.5m | 20.9 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 139.6K | 8.05M | 21.8K | 3.2K | 8.21M | $5.21 | 11.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 116.4K | 5.87M | 15.7K | 2.0K | 6.00M | $3.91 | 18.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 35.5K | 570.4K | 4.1K | 391 | 610.1K | $0.68 | 2.6m | 1.7 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 170.2K | 12.21M | 29.0K | 7.8K | 12.41M | $7.41 | 15.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 238.0K | 19.86M | 38.7K | 12.8K | 20.13M | $11.40 | 20.2m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 93.9K | 3.85M | 12.8K | 1.8K | 3.96M | $2.81 | 7.4m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 144.3K | 7.33M | 23.8K | 3.0K | 7.50M | $5.04 | 11.4m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 94.3K | 2.97M | 14.7K | 1.4K | 3.08M | $2.53 | 7.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 65.4K | 1.88M | 9.4K | 847 | 1.95M | $1.65 | 5.0m | 0.0 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 70.2K | 2.10M | 11.0K | 1.5K | 2.18M | $1.84 | 6.0m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 79.2K | 3.25M | 15.4K | 1.3K | 3.34M | $2.55 | 10.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 85.6K | 2.63M | 11.2K | 815 | 2.73M | $2.18 | 6.2m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 78.9K | 1.98M | 10.8K | 480 | 2.07M | $1.86 | 5.8m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 365.1K | 32.93M | 59.8K | 9.5K | 33.35M | $18.48 | 42.8m | 2.1 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 91.8K | 3.92M | 15.2K | 821 | 4.02M | $2.91 | 9.5m | 22.4 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 40.3K | 852.7K | 4.5K | 737 | 897.6K | $0.84 | 3.6m | 0.7 |
| 2 | PASS | 25.0K | 1.55M | 4.3K | 373 | 1.58M | $0.99 | 3.6m | 0.3 |
| 3 | PASS | 14.6K | 1.47M | 2.9K | 366 | 1.49M | $0.82 | 2.3m | 0.8 |
| 4 | PASS | 32.2K | 2.01M | 4.3K | 792 | 2.05M | $1.24 | 2.7m | 0.1 |
| 5 | PASS | 18.0K | 2.06M | 3.3K | 460 | 2.09M | $1.10 | 2.0m | 0.2 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 88.4K | 10.25M | 14.8K | 3.2K | 10.35M | $5.40 | 8.0m | 0.0 |
| 8 | PASS | 18.0K | 3.19M | 3.0K | 408 | 3.21M | $1.54 | 1.9m | 0.0 |
| 9 | PASS | 26.6K | 5.52M | 6.8K | 2.1K | 5.55M | $2.69 | 4.2m | 0.0 |
| 10 | PASS | 34.0K | 1.54M | 2.4K | 162 | 1.58M | $0.99 | 3.0m | 0.4 |
| 11 | PASS | 10.2K | 447.0K | 2.1K | 74 | 459.4K | $0.35 | 2.0m | 8.8 |
| 12 | PASS | 7.3K | 436.5K | 1.6K | 40 | 445.3K | $0.30 | 1.5m | 11.3 |
| 13 | PASS | 12.1K | 706.2K | 2.7K | 129 | 721.0K | $0.49 | 2.6m | 4.3 |
| 14 | PASS | 26.4K | 1.61M | 4.4K | 471 | 1.64M | $1.03 | 2.6m | 0.3 |
| 15 | PASS | 12.0K | 1.28M | 2.6K | 191 | 1.29M | $0.71 | 2.8m | 1.4 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.7K | 69.5K | 846 | 0 | 86.1K | $0.19 | 0.6m | 20.4 |
| 2 | PASS | 2.9K | 67.8K | 515 | 0 | 71.2K | $0.07 | 0.4m | 38.5 |
| 3 | PASS | 3.4K | 80.5K | 451 | 0 | 84.4K | $0.08 | 0.4m | 37.4 |
| 4 | PASS | 2.8K | 116.8K | 552 | 9 | 120.2K | $0.09 | 0.4m | 34.2 |
| 5 | PASS | 3.6K | 158.5K | 984 | 36 | 163.0K | $0.13 | 0.6m | 26.4 |
| 6 | PASS | 5.9K | 156.6K | 870 | 9 | 163.3K | $0.14 | 0.6m | 25.1 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 6.5K | 224.7K | 1.2K | 118 | 232.4K | $0.19 | 0.7m | 19.7 |
| 9 | PASS | 7.7K | 315.5K | 1.0K | 14 | 324.2K | $0.23 | 0.7m | 16.3 |
| 10 | PASS | 3.5K | 200.2K | 509 | 0 | 204.3K | $0.13 | 0.4m | 29.5 |
| 11 | PASS | 2.2K | 264.6K | 640 | 0 | 267.4K | $0.15 | 0.5m | 25.2 |
| 12 | PASS | 17.3K | 703.2K | 3.1K | 276 | 723.6K | $0.54 | 1.9m | 3.3 |
| 13 | PASS | 5.9K | 446.2K | 1.4K | 157 | 453.5K | $0.28 | 0.8m | 12.4 |
| 14 | PASS | 11.9K | 751.4K | 2.5K | 192 | 765.8K | $0.50 | 1.3m | 4.2 |
| 15 | PASS | 2.3K | 359.8K | 763 | 10 | 362.9K | $0.19 | 0.5m | 20.4 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 168.6K | 12.29M | 22.7K | 4.2K | 12.48M | $7.18 | 16.2m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 133.9K | 7.95M | 17.3K | 1.9K | 8.10M | $4.94 | 26.1m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 37.0K | 548.7K | 4.5K | 400 | 590.2K | $0.70 | 2.5m | 1.5 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 149.7K | 9.85M | 24.5K | 5.3K | 10.02M | $6.12 | 13.7m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 231.7K | 18.84M | 33.3K | 7.4K | 19.11M | $10.72 | 17.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 107.1K | 5.14M | 15.9K | 2.8K | 5.26M | $3.55 | 8.6m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 184.2K | 11.01M | 30.2K | 4.1K | 11.23M | $7.09 | 14.2m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 93.3K | 2.50M | 16.3K | 1.8K | 2.61M | $2.40 | 7.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 63.7K | 1.74M | 9.7K | 972 | 1.81M | $1.59 | 4.9m | 0.0 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 69.6K | 1.97M | 10.4K | 820 | 2.05M | $1.76 | 6.1m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 83.7K | 3.48M | 16.1K | 1.4K | 3.58M | $2.70 | 8.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 93.3K | 3.13M | 12.6K | 1.1K | 3.23M | $2.50 | 7.4m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 80.2K | 1.94M | 10.8K | 539 | 2.03M | $1.85 | 5.5m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 361.9K | 35.12M | 65.5K | 10.7K | 35.55M | $19.57 | 43.0m | 2.2 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 98.1K | 4.51M | 18.2K | 952 | 4.63M | $3.32 | 9.6m | 20.9 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 40.8K | 817.1K | 4.4K | 793 | 862.4K | $0.83 | 3.0m | 0.8 |
| 2 | PASS | 27.0K | 1.69M | 4.8K | 315 | 1.72M | $1.08 | 3.4m | 0.2 |
| 3 | PASS | 16.0K | 1.53M | 3.5K | 284 | 1.55M | $0.88 | 2.2m | 0.6 |
| 4 | PASS | 31.0K | 2.62M | 5.2K | 909 | 2.65M | $1.50 | 3.0m | 0.0 |
| 5 | PASS | 16.8K | 1.96M | 3.5K | 636 | 1.98M | $1.06 | 2.1m | 0.2 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 89.4K | 10.65M | 16.9K | 4.5K | 10.76M | $5.65 | 8.6m | 0.0 |
| 8 | PASS | 19.5K | 3.91M | 4.5K | 830 | 3.94M | $1.90 | 2.6m | 0.0 |
| 9 | PASS | 30.5K | 5.91M | 7.0K | 1.6K | 5.95M | $2.89 | 3.9m | 0.0 |
| 10 | PASS | 22.0K | 1.03M | 2.8K | 109 | 1.06M | $0.70 | 3.5m | 1.5 |
| 11 | PASS | 8.5K | 489.5K | 2.0K | 71 | 500.0K | $0.34 | 1.5m | 9.0 |
| 12 | PASS | 6.7K | 400.5K | 1.4K | 61 | 408.6K | $0.27 | 1.7m | 12.9 |
| 13 | PASS | 11.2K | 752.5K | 2.2K | 96 | 766.0K | $0.48 | 2.3m | 4.5 |
| 14 | PASS | 30.1K | 1.99M | 4.8K | 397 | 2.02M | $1.23 | 2.9m | 0.1 |
| 15 | PASS | 12.4K | 1.37M | 2.5K | 148 | 1.38M | $0.75 | 2.3m | 1.2 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.4K | 68.7K | 1.0K | 0 | 85.1K | $0.19 | 0.6m | 19.9 |
| 2 | PASS | 2.9K | 67.0K | 502 | 0 | 70.4K | $0.07 | 0.4m | 38.6 |
| 3 | PASS | 3.4K | 79.2K | 457 | 0 | 83.1K | $0.08 | 0.3m | 38.8 |
| 4 | PASS | 2.8K | 115.5K | 575 | 10 | 118.8K | $0.09 | 0.4m | 34.2 |
| 5 | PASS | 5.8K | 246.3K | 1.7K | 47 | 253.7K | $0.21 | 0.9m | 17.3 |
| 6 | PASS | 4.0K | 160.0K | 888 | 8 | 164.8K | $0.13 | 0.5m | 27.2 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.7K | 307.0K | 1.5K | 125 | 316.1K | $0.24 | 0.8m | 15.0 |
| 9 | PASS | 10.6K | 272.5K | 980 | 6 | 284.1K | $0.23 | 0.6m | 16.4 |
| 10 | PASS | 4.0K | 206.1K | 566 | 24 | 210.6K | $0.14 | 0.4m | 28.6 |
| 11 | PASS | 2.4K | 273.5K | 682 | 0 | 276.6K | $0.16 | 0.4m | 25.2 |
| 12 | PASS | 19.2K | 732.6K | 3.7K | 221 | 755.5K | $0.59 | 1.7m | 2.6 |
| 13 | PASS | 7.9K | 717.6K | 2.3K | 256 | 727.9K | $0.44 | 1.1m | 5.5 |
| 14 | PASS | 9.7K | 888.7K | 2.6K | 249 | 901.0K | $0.54 | 1.3m | 3.4 |
| 15 | PASS | 2.4K | 374.8K | 757 | 6 | 378.0K | $0.20 | 0.4m | 20.4 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | FAIL | 150.5K | 10.60M | 21.8K | 3.2K | 10.77M | $6.31 | 17.0m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 117.9K | 6.45M | 16.1K | 1.5K | 6.58M | $4.17 | 23.0m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 36.5K | 571.0K | 4.4K | 399 | 611.8K | $0.70 | 2.9m | 1.5 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 150.4K | 8.17M | 23.8K | 6.1K | 8.35M | $5.43 | 14.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 207.6K | 14.54M | 32.5K | 9.1K | 14.78M | $8.77 | 17.9m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 120.3K | 5.19M | 16.8K | 4.1K | 5.32M | $3.71 | 9.5m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 205.3K | 13.69M | 35.3K | 5.9K | 13.93M | $8.53 | 24.9m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 96.8K | 3.25M | 16.0K | 1.7K | 3.36M | $2.71 | 8.4m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 66.2K | 1.71M | 9.7K | 657 | 1.79M | $1.60 | 4.9m | 0.0 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 81.3K | 2.73M | 12.0K | 1.3K | 2.83M | $2.23 | 6.1m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 88.1K | 3.62M | 15.7K | 1.4K | 3.73M | $2.78 | 9.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 71.8K | 2.05M | 10.1K | 584 | 2.13M | $1.80 | 5.4m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 80.0K | 2.09M | 10.4K | 681 | 2.18M | $1.89 | 5.5m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 352.1K | 33.67M | 56.0K | 7.5K | 34.07M | $18.52 | 40.2m | 2.0 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 92.9K | 3.73M | 15.0K | 617 | 3.83M | $2.83 | 8.3m | 23.0 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 37.1K | 707.8K | 4.0K | 582 | 748.8K | $0.74 | 2.9m | 1.2 |
| 2 | PASS | 24.5K | 1.56M | 4.5K | 197 | 1.59M | $1.00 | 3.8m | 0.3 |
| 3 | PASS | 12.5K | 885.0K | 2.3K | 197 | 899.8K | $0.54 | 2.0m | 3.3 |
| 4 | PASS | 30.2K | 1.60M | 4.0K | 678 | 1.63M | $1.04 | 2.3m | 0.3 |
| 5 | PASS | 13.8K | 1.78M | 2.6K | 327 | 1.80M | $0.93 | 2.4m | 0.5 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 83.0K | 9.87M | 13.6K | 2.6K | 9.96M | $5.15 | 8.0m | 0.0 |
| 8 | PASS | 21.4K | 4.04M | 3.9K | 624 | 4.06M | $1.94 | 2.9m | 0.0 |
| 9 | PASS | 28.6K | 4.74M | 5.4K | 1.2K | 4.77M | $2.34 | 3.7m | 0.0 |
| 10 | PASS | 19.5K | 3.63M | 2.7K | 332 | 3.65M | $1.72 | 1.9m | 0.0 |
| 11 | PASS | 17.4K | 1.02M | 1.9K | 15 | 1.04M | $0.62 | 2.1m | 2.2 |
| 12 | PASS | 8.7K | 286.7K | 1.3K | 36 | 296.7K | $0.24 | 1.2m | 15.2 |
| 13 | PASS | 13.5K | 763.5K | 2.9K | 155 | 779.9K | $0.53 | 2.1m | 3.5 |
| 14 | PASS | 29.8K | 1.64M | 4.1K | 368 | 1.68M | $1.06 | 2.8m | 0.2 |
| 15 | PASS | 12.2K | 1.15M | 2.7K | 124 | 1.17M | $0.67 | 2.1m | 1.8 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.7K | 69.1K | 944 | 0 | 85.8K | $0.19 | 0.6m | 20.0 |
| 2 | PASS | 2.8K | 67.6K | 495 | 0 | 70.9K | $0.07 | 0.3m | 39.8 |
| 3 | PASS | 3.8K | 80.1K | 448 | 0 | 84.3K | $0.08 | 0.3m | 38.5 |
| 4 | PASS | 2.7K | 93.9K | 507 | 0 | 97.1K | $0.08 | 0.3m | 37.4 |
| 5 | PASS | 3.7K | 160.4K | 1.0K | 22 | 165.1K | $0.13 | 0.6m | 26.3 |
| 6 | PASS | 5.0K | 155.0K | 852 | 10 | 160.8K | $0.14 | 0.5m | 26.5 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 8.1K | 264.0K | 1.4K | 106 | 273.4K | $0.22 | 0.8m | 16.4 |
| 9 | PASS | 6.8K | 224.8K | 817 | 0 | 232.5K | $0.18 | 0.5m | 21.7 |
| 10 | PASS | 3.6K | 200.6K | 510 | 0 | 204.7K | $0.13 | 0.4m | 29.4 |
| 11 | PASS | 2.3K | 265.3K | 654 | 0 | 268.2K | $0.15 | 0.4m | 25.6 |
| 12 | PASS | 18.2K | 640.3K | 3.0K | 237 | 661.4K | $0.52 | 1.4m | 3.7 |
| 13 | PASS | 7.5K | 457.2K | 1.5K | 105 | 466.2K | $0.30 | 0.8m | 11.2 |
| 14 | PASS | 10.2K | 683.5K | 2.1K | 126 | 695.8K | $0.44 | 1.0m | 5.5 |
| 15 | PASS | 2.6K | 363.8K | 779 | 11 | 367.2K | $0.20 | 0.4m | 20.4 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 128.3K | 7.82M | 17.1K | 2.2K | 7.96M | $4.84 | 13.1m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 117.5K | 5.91M | 14.9K | 1.8K | 6.04M | $3.90 | 19.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 28.5K | 296.2K | 2.5K | 169 | 327.3K | $0.45 | 1.6m | 5.3 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 140.0K | 6.49M | 21.4K | 5.6K | 6.65M | $4.57 | 10.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 208.4K | 15.54M | 31.0K | 8.4K | 15.78M | $9.12 | 16.2m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 100.7K | 4.10M | 13.9K | 1.7K | 4.21M | $3.00 | 8.3m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 172.4K | 9.68M | 24.8K | 2.2K | 9.88M | $6.24 | 12.4m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 89.6K | 2.55M | 14.6K | 1.3K | 2.66M | $2.32 | 7.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 59.0K | 1.49M | 8.4K | 579 | 1.56M | $1.40 | 4.4m | 0.0 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 71.0K | 2.01M | 10.8K | 1.2K | 2.09M | $1.80 | 5.6m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 81.1K | 3.04M | 16.1K | 1.5K | 3.14M | $2.51 | 8.8m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 71.2K | 1.79M | 9.1K | 670 | 1.88M | $1.65 | 4.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 79.7K | 1.76M | 10.4K | 466 | 1.85M | $1.76 | 5.3m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 358.8K | 32.51M | 56.8K | 7.9K | 32.93M | $18.15 | 39.6m | 2.1 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 88.3K | 3.67M | 15.9K | 561 | 3.77M | $2.81 | 8.3m | 23.1 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 38.6K | 731.1K | 4.2K | 571 | 773.8K | $0.77 | 3.3m | 1.1 |
| 2 | PASS | 23.3K | 1.29M | 3.9K | 205 | 1.32M | $0.86 | 3.4m | 0.7 |
| 3 | PASS | 13.9K | 1.10M | 2.9K | 197 | 1.12M | $0.67 | 2.2m | 1.8 |
| 4 | PASS | 24.8K | 1.39M | 3.8K | 518 | 1.42M | $0.91 | 2.1m | 0.5 |
| 5 | PASS | 12.3K | 1.38M | 2.4K | 255 | 1.40M | $0.74 | 1.8m | 1.2 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 89.3K | 9.61M | 13.8K | 2.8K | 9.71M | $5.11 | 8.5m | 0.0 |
| 8 | PASS | 20.2K | 3.40M | 3.5K | 579 | 3.42M | $1.66 | 1.8m | 0.0 |
| 9 | PASS | 29.1K | 5.96M | 6.8K | 1.6K | 6.00M | $2.89 | 5.0m | 0.0 |
| 10 | PASS | 14.6K | 3.08M | 2.2K | 176 | 3.09M | $1.44 | 1.4m | 0.0 |
| 11 | PASS | 30.8K | 1.24M | 2.0K | 77 | 1.27M | $0.82 | 2.1m | 0.8 |
| 12 | PASS | 8.1K | 310.4K | 1.4K | 28 | 319.9K | $0.25 | 1.2m | 14.6 |
| 13 | PASS | 10.3K | 527.3K | 2.5K | 134 | 540.1K | $0.39 | 1.9m | 7.0 |
| 14 | PASS | 32.1K | 1.37M | 5.0K | 562 | 1.40M | $1.00 | 2.6m | 0.3 |
| 15 | PASS | 11.4K | 1.13M | 2.5K | 201 | 1.14M | $0.64 | 2.3m | 2.0 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 15.6K | 70.2K | 929 | 0 | 86.7K | $0.19 | 0.5m | 20.5 |
| 2 | PASS | 3.4K | 67.4K | 519 | 0 | 71.3K | $0.07 | 0.3m | 38.6 |
| 3 | PASS | 3.2K | 81.8K | 439 | 0 | 85.4K | $0.08 | 0.3m | 39.4 |
| 4 | PASS | 2.7K | 117.7K | 580 | 10 | 121.0K | $0.09 | 0.4m | 33.8 |
| 5 | PASS | 3.6K | 186.7K | 1.1K | 28 | 191.4K | $0.15 | 0.6m | 24.6 |
| 6 | PASS | 4.4K | 152.9K | 862 | 8 | 158.1K | $0.13 | 0.5m | 27.2 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 7.1K | 216.1K | 1.1K | 108 | 224.4K | $0.19 | 0.6m | 20.0 |
| 9 | PASS | 7.4K | 262.7K | 974 | 0 | 271.1K | $0.20 | 0.6m | 18.9 |
| 10 | PASS | 3.6K | 195.5K | 517 | 0 | 199.6K | $0.13 | 0.3m | 30.9 |
| 11 | PASS | 2.2K | 258.6K | 663 | 0 | 261.5K | $0.15 | 0.4m | 26.5 |
| 12 | PASS | 17.1K | 619.5K | 3.3K | 182 | 639.8K | $0.52 | 1.5m | 3.8 |
| 13 | PASS | 6.6K | 440.1K | 1.9K | 112 | 448.7K | $0.31 | 0.9m | 10.9 |
| 14 | PASS | 9.4K | 654.1K | 2.2K | 102 | 665.7K | $0.43 | 1.0m | 6.0 |
| 15 | PASS | 2.1K | 346.9K | 756 | 11 | 349.8K | $0.19 | 0.4m | 21.7 |
