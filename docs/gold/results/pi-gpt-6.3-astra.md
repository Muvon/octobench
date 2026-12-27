# GOLD rounds — pi gpt-6.3-astra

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
| r1 | 12/13 | 28/28 | 2 | 1.40M | 119.00M | 267.1K | 67.8K | 120.74M | $72.22 | 257.6m | 9.3 |
| r2 | 11/13 | 28/28 | 2 | 1.67M | 123.59M | 281.4K | 59.5K | 125.60M | $76.43 | 257.1m | 8.4 |
| r3 | 12/13 | 28/28 | 2 | 1.43M | 112.78M | 268.2K | 67.0K | 114.54M | $69.92 | 238.3m | 8.2 |
| r4 | 11/13 | 28/28 | 2 | 1.61M | 119.61M | 277.1K | 66.9K | 121.56M | $74.47 | 270.6m | 9.1 |
| r5 | 10/13 | 28/28 | 2 | 1.61M | 120.32M | 276.8K | 68.7K | 122.28M | $74.86 | 255.3m | 8.9 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 5/5 rounds | 7.32M | $4.56 | 18.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 5.51M | $3.64 | 16.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 518.4K | $0.58 | 4.2m | 4.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 8.74M | $5.52 | 26.2m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 3/5 rounds | 14.16M | $8.21 | 29.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 4.97M | $3.23 | 13.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 3/5 rounds | 12.13M | $7.27 | 22.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 3.67M | $3.06 | 12.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 1.11M | $1.12 | 5.5m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 1.79M | $1.57 | 9.5m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 2.95M | $2.45 | 13.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 2.88M | $2.13 | 9.8m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 1.46M | $1.43 | 6.3m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 70/70 turns | 45.78M | $24.12 | 58.1m | 0.7 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 70/70 turns | 3.51M | $2.57 | 10.5m | 24.7 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 113.3K | 8.45M | 18.8K | 3.7K | 8.58M | $5.18 | 21.4m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 89.4K | 5.40M | 15.5K | 3.4K | 5.51M | $3.64 | 13.3m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 24.8K | 488.9K | 4.1K | 568 | 518.4K | $0.58 | 4.2m | 2.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 137.4K | 13.62M | 22.3K | 14.9K | 13.79M | $8.04 | 34.1m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 124.5K | 10.05M | 19.0K | 9.9K | 10.20M | $6.17 | 24.5m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 80.5K | 4.69M | 12.5K | 3.6K | 4.79M | $3.17 | 12.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 135.9K | 11.96M | 27.3K | 7.7K | 12.13M | $7.27 | 21.1m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 73.2K | 3.00M | 17.7K | 1.9K | 3.09M | $2.57 | 10.6m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 41.1K | 1.06M | 8.6K | 699 | 1.11M | $1.13 | 5.5m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 45.1K | 1.48M | 9.9K | 1.7K | 1.54M | $1.42 | 7.7m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 74.9K | 3.10M | 18.4K | 3.4K | 3.20M | $2.71 | 16.4m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 68.8K | 3.67M | 13.8K | 1.5K | 3.76M | $2.63 | 10.8m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 48.8K | 1.27M | 10.0K | 498 | 1.33M | $1.32 | 5.7m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 278.0K | 48.11M | 52.6K | 13.8K | 48.46M | $24.12 | 59.3m | 0.6 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 67.3K | 2.65M | 16.5K | 460 | 2.74M | $2.28 | 10.3m | 26.6 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 27.8K | 681.5K | 4.3K | 1.2K | 714.8K | $0.72 | 5.5m | 1.4 |
| 2 | PASS | 21.5K | 1.20M | 5.5K | 322 | 1.23M | $0.88 | 5.4m | 0.6 |
| 3 | PASS | 9.4K | 758.8K | 2.4K | 266 | 770.8K | $0.49 | 1.9m | 4.4 |
| 4 | PASS | 17.9K | 1.56M | 2.8K | 626 | 1.58M | $0.91 | 2.9m | 0.5 |
| 5 | PASS | 11.9K | 1.48M | 2.5K | 342 | 1.49M | $0.80 | 2.1m | 0.9 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 66.2K | 10.33M | 12.1K | 3.9K | 10.41M | $5.30 | 12.8m | 0.0 |
| 8 | PASS | 16.5K | 2.95M | 3.1K | 754 | 2.97M | $1.46 | 3.0m | 0.0 |
| 9 | PASS | 23.3K | 4.58M | 5.4K | 1.7K | 4.62M | $2.30 | 5.1m | 0.0 |
| 10 | PASS | 10.2K | 2.59M | 1.7K | 154 | 2.60M | $1.19 | 2.7m | 0.1 |
| 11 | PASS | 8.6K | 2.91M | 1.8K | 241 | 2.92M | $1.31 | 1.7m | 0.1 |
| 12 | PASS | 6.3K | 2.37M | 1.3K | 118 | 2.38M | $1.06 | 1.7m | 0.2 |
| 13 | PASS | 13.5K | 3.86M | 2.1K | 274 | 3.87M | $1.75 | 4.3m | 0.0 |
| 14 | PASS | 33.9K | 8.49M | 5.1K | 3.2K | 8.53M | $4.00 | 6.5m | 0.0 |
| 15 | PASS | 11.1K | 4.35M | 2.5K | 639 | 4.37M | $1.96 | 3.8m | 0.0 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.4K | 32.7K | 1.1K | 0 | 39.3K | $0.10 | 0.8m | 30.6 |
| 2 | PASS | 6.7K | 21.9K | 400 | 0 | 29.0K | $0.08 | 0.3m | 38.0 |
| 3 | PASS | 2.8K | 36.6K | 409 | 0 | 39.8K | $0.05 | 0.3m | 43.1 |
| 4 | PASS | 2.4K | 71.6K | 645 | 23 | 74.7K | $0.07 | 0.5m | 35.4 |
| 5 | PASS | 2.3K | 97.0K | 1.1K | 15 | 100.3K | $0.10 | 0.7m | 30.6 |
| 6 | PASS | 4.0K | 104.6K | 825 | 9 | 109.3K | $0.11 | 0.6m | 30.0 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 5.7K | 155.7K | 1.0K | 56 | 162.5K | $0.15 | 0.8m | 23.8 |
| 9 | PASS | 6.0K | 254.9K | 993 | 8 | 261.9K | $0.19 | 0.7m | 19.6 |
| 10 | PASS | 3.3K | 129.6K | 551 | 0 | 133.5K | $0.10 | 0.4m | 33.2 |
| 11 | PASS | 2.2K | 174.8K | 692 | 0 | 177.7K | $0.12 | 0.5m | 29.5 |
| 12 | PASS | 13.0K | 613.7K | 5.2K | 137 | 632.1K | $0.56 | 2.5m | 3.0 |
| 13 | PASS | 5.3K | 362.8K | 1.2K | 94 | 369.4K | $0.24 | 0.8m | 15.3 |
| 14 | PASS | 7.0K | 348.7K | 1.7K | 118 | 357.5K | $0.27 | 1.0m | 13.0 |
| 15 | PASS | 1.2K | 247.9K | 755 | 0 | 249.9K | $0.14 | 0.5m | 26.4 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 133.6K | 10.19M | 20.9K | 4.1K | 10.35M | $6.15 | 18.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 108.9K | 8.06M | 18.0K | 5.3K | 8.19M | $5.03 | 20.5m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 19.9K | 281.5K | 3.2K | 334 | 304.9K | $0.41 | 3.1m | 6.3 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 115.1K | 7.82M | 18.4K | 10.0K | 7.96M | $5.19 | 22.8m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 146.4K | 13.98M | 23.1K | 13.0K | 14.16M | $8.21 | 29.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 93.5K | 5.64M | 15.5K | 3.2K | 5.75M | $3.75 | 13.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 160.4K | 15.12M | 29.9K | 5.3K | 15.32M | $8.74 | 23.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 77.9K | 5.13M | 19.7K | 2.0K | 5.23M | $3.55 | 13.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 42.8K | 995.7K | 8.6K | 897 | 1.05M | $1.12 | 5.4m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 58.9K | 2.41M | 12.9K | 1.5K | 2.49M | $2.01 | 9.5m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 56.5K | 2.16M | 14.5K | 1.1K | 2.23M | $1.94 | 14.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 59.1K | 2.81M | 12.3K | 1.1K | 2.88M | $2.13 | 9.8m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 48.9K | 1.31M | 10.9K | 341 | 1.37M | $1.36 | 6.3m | 0.1 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 480.2K | 43.25M | 55.6K | 10.7K | 43.80M | $23.80 | 53.7m | 0.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 68.0K | 4.44M | 17.9K | 507 | 4.52M | $3.06 | 11.8m | 23.6 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 29.8K | 706.3K | 4.3K | 1.1K | 741.5K | $0.74 | 4.7m | 1.3 |
| 2 | PASS | 22.3K | 1.26M | 5.3K | 383 | 1.29M | $0.91 | 5.1m | 0.5 |
| 3 | PASS | 11.6K | 942.6K | 2.9K | 327 | 957.4K | $0.60 | 2.5m | 2.5 |
| 4 | PASS | 22.0K | 1.65M | 2.9K | 680 | 1.67M | $0.98 | 2.8m | 0.4 |
| 5 | PASS | 14.2K | 1.94M | 2.6K | 438 | 1.96M | $1.01 | 2.4m | 0.3 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 67.3K | 8.71M | 11.7K | 2.8K | 8.80M | $4.61 | 9.6m | 0.0 |
| 8 | PASS | 19.6K | 3.41M | 3.5K | 958 | 3.43M | $1.70 | 3.9m | 0.0 |
| 9 | PASS | 24.1K | 4.98M | 5.8K | 1.5K | 5.01M | $2.48 | 5.6m | 0.0 |
| 10 | PASS | 13.4K | 2.61M | 1.5K | 125 | 2.62M | $1.22 | 1.7m | 0.1 |
| 11 | PASS | 8.9K | 3.19M | 2.0K | 443 | 3.20M | $1.45 | 2.0m | 0.0 |
| 12 | PASS | 5.3K | 2.35M | 1.1K | 122 | 2.36M | $1.03 | 1.9m | 0.3 |
| 13 | PASS | 15.8K | 3.95M | 2.5K | 381 | 3.97M | $1.82 | 2.8m | 0.0 |
| 14 | PASS | 212.2K | 6.54M | 6.7K | 1.4K | 6.76M | $4.64 | 5.8m | 0.0 |
| 15 | PASS | 13.7K | 1.01M | 2.7K | 196 | 1.03M | $0.63 | 2.7m | 2.1 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 4.8K | 24.9K | 869 | 0 | 30.5K | $0.08 | 0.6m | 33.4 |
| 2 | PASS | 2.6K | 36.8K | 520 | 0 | 39.9K | $0.06 | 0.4m | 39.6 |
| 3 | PASS | 2.7K | 53.3K | 386 | 0 | 56.4K | $0.06 | 0.4m | 40.9 |
| 4 | PASS | 2.2K | 67.5K | 520 | 0 | 70.2K | $0.07 | 0.4m | 38.3 |
| 5 | PASS | 3.0K | 124.2K | 1.1K | 12 | 128.4K | $0.12 | 0.7m | 27.7 |
| 6 | PASS | 5.0K | 126.3K | 745 | 10 | 132.1K | $0.12 | 0.5m | 28.2 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 5.8K | 239.5K | 1.2K | 89 | 246.5K | $0.19 | 0.9m | 19.0 |
| 9 | PASS | 6.2K | 295.4K | 1.0K | 0 | 302.7K | $0.21 | 0.8m | 17.7 |
| 10 | PASS | 3.2K | 203.9K | 522 | 0 | 207.6K | $0.13 | 0.4m | 28.9 |
| 11 | PASS | 1.9K | 217.7K | 576 | 0 | 220.2K | $0.13 | 0.4m | 28.7 |
| 12 | PASS | 14.0K | 1.09M | 5.2K | 153 | 1.11M | $0.76 | 2.8m | 1.1 |
| 13 | PASS | 6.2K | 490.7K | 1.8K | 87 | 498.7K | $0.32 | 1.0m | 10.1 |
| 14 | PASS | 8.2K | 934.7K | 2.3K | 156 | 945.4K | $0.54 | 1.5m | 3.4 |
| 15 | PASS | 2.2K | 531.6K | 1.1K | 0 | 534.9K | $0.28 | 0.7m | 12.8 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 109.5K | 6.99M | 17.7K | 4.2K | 7.12M | $4.55 | 18.4m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 89.4K | 4.33M | 13.7K | 2.5K | 4.43M | $3.09 | 10.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 24.3K | 585.3K | 4.6K | 740 | 615.0K | $0.64 | 4.7m | 2.0 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 112.9K | 8.60M | 18.4K | 11.1K | 8.74M | $5.52 | 24.3m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 155.0K | 15.30M | 23.4K | 16.0K | 15.49M | $8.94 | 34.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 80.0K | 4.53M | 13.0K | 5.2K | 4.63M | $3.18 | 14.6m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 134.0K | 9.94M | 26.6K | 5.1K | 10.11M | $6.32 | 19.6m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 85.7K | 3.56M | 20.2K | 3.5K | 3.67M | $3.06 | 12.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 44.1K | 1.54M | 9.4K | 1.0K | 1.60M | $1.39 | 6.6m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 57.6K | 2.35M | 13.0K | 1.7K | 2.42M | $1.99 | 9.5m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 72.2K | 3.01M | 16.1K | 1.5K | 3.10M | $2.49 | 11.5m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 56.8K | 1.72M | 10.0K | 1.1K | 1.79M | $1.58 | 6.5m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 53.2K | 1.39M | 10.4K | 630 | 1.46M | $1.43 | 6.2m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 282.7K | 44.87M | 54.4K | 12.1K | 45.22M | $22.87 | 47.9m | 0.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 67.8K | 4.06M | 17.4K | 637 | 4.15M | $2.89 | 11.1m | 23.4 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 28.0K | 683.6K | 4.7K | 1.1K | 717.5K | $0.73 | 5.0m | 1.3 |
| 2 | PASS | 22.4K | 1.38M | 5.3K | 242 | 1.41M | $0.95 | 4.7m | 0.4 |
| 3 | PASS | 10.5K | 892.6K | 2.5K | 221 | 905.7K | $0.55 | 1.7m | 3.2 |
| 4 | PASS | 16.7K | 1.61M | 2.9K | 500 | 1.63M | $0.91 | 2.5m | 0.5 |
| 5 | PASS | 15.0K | 1.79M | 3.1K | 450 | 1.81M | $0.98 | 2.4m | 0.4 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 59.3K | 7.09M | 9.5K | 2.7K | 7.16M | $3.80 | 7.7m | 0.0 |
| 8 | PASS | 12.5K | 2.84M | 2.6K | 548 | 2.86M | $1.36 | 2.3m | 0.1 |
| 9 | PASS | 23.6K | 4.61M | 5.6K | 1.7K | 4.64M | $2.32 | 4.9m | 0.0 |
| 10 | PASS | 12.8K | 2.52M | 1.7K | 168 | 2.54M | $1.18 | 2.3m | 0.1 |
| 11 | PASS | 11.5K | 3.50M | 3.4K | 348 | 3.51M | $1.64 | 2.2m | 0.0 |
| 12 | PASS | 3.4K | 1.70M | 1.1K | 73 | 1.71M | $0.76 | 1.5m | 1.1 |
| 13 | PASS | 14.7K | 4.25M | 2.9K | 386 | 4.27M | $1.95 | 2.9m | 0.0 |
| 14 | PASS | 40.4K | 7.57M | 6.3K | 3.0K | 7.62M | $3.72 | 5.1m | 0.0 |
| 15 | PASS | 12.1K | 4.42M | 2.9K | 635 | 4.44M | $2.01 | 2.7m | 0.0 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.5K | 28.1K | 912 | 0 | 34.5K | $0.09 | 0.6m | 32.0 |
| 2 | PASS | 6.9K | 36.6K | 475 | 0 | 44.0K | $0.09 | 0.4m | 35.1 |
| 3 | PASS | 2.7K | 57.3K | 388 | 0 | 60.4K | $0.06 | 0.4m | 40.5 |
| 4 | PASS | 2.2K | 71.5K | 526 | 0 | 74.2K | $0.07 | 0.4m | 38.1 |
| 5 | PASS | 2.9K | 127.1K | 1.1K | 53 | 131.2K | $0.12 | 0.8m | 27.4 |
| 6 | PASS | 4.5K | 146.8K | 885 | 9 | 152.1K | $0.13 | 0.6m | 26.7 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 6.0K | 290.6K | 1.2K | 80 | 297.9K | $0.22 | 0.9m | 16.9 |
| 9 | PASS | 6.3K | 329.0K | 1.0K | 11 | 336.4K | $0.22 | 0.8m | 16.3 |
| 10 | PASS | 2.0K | 234.4K | 564 | 0 | 236.9K | $0.13 | 0.4m | 27.9 |
| 11 | PASS | 1.6K | 210.5K | 607 | 0 | 212.7K | $0.12 | 0.4m | 29.3 |
| 12 | PASS | 11.8K | 937.8K | 5.0K | 178 | 954.7K | $0.68 | 2.6m | 1.7 |
| 13 | PASS | 6.4K | 459.1K | 1.8K | 136 | 467.5K | $0.31 | 1.1m | 10.4 |
| 14 | PASS | 7.5K | 758.2K | 2.1K | 162 | 767.9K | $0.45 | 1.3m | 5.2 |
| 15 | PASS | 1.6K | 373.2K | 710 | 8 | 375.5K | $0.19 | 0.5m | 20.8 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 108.8K | 7.10M | 19.0K | 2.4K | 7.23M | $4.56 | 18.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 109.2K | 6.91M | 16.8K | 3.3K | 7.04M | $4.44 | 16.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 13.7K | 151.8K | 2.3K | 242 | 168.1K | $0.27 | 2.2m | 12.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 110.5K | 8.13M | 19.6K | 11.1K | 8.27M | $5.36 | 26.9m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 154.0K | 15.86M | 22.7K | 13.5K | 16.05M | $9.03 | 34.3m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 80.9K | 5.49M | 13.9K | 3.3K | 5.59M | $3.53 | 14.0m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 138.7K | 11.79M | 29.9K | 6.1K | 11.96M | $7.27 | 22.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 70.8K | 2.86M | 17.0K | 2.1K | 2.95M | $2.47 | 11.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 37.4K | 993.7K | 8.1K | 774 | 1.04M | $1.05 | 5.6m | 0.3 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 44.7K | 1.58M | 11.3K | 1.3K | 1.64M | $1.49 | 8.1m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 67.4K | 2.86M | 17.0K | 2.2K | 2.95M | $2.45 | 13.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 70.5K | 3.82M | 14.8K | 2.0K | 3.91M | $2.76 | 13.0m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 58.7K | 2.32M | 11.2K | 879 | 2.39M | $1.88 | 10.0m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 471.3K | 46.66M | 55.8K | 17.0K | 47.21M | $25.35 | 62.6m | 0.6 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 72.4K | 3.08M | 17.8K | 725 | 3.17M | $2.55 | 10.5m | 25.1 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 24.6K | 577.4K | 3.9K | 689 | 606.6K | $0.61 | 4.5m | 2.4 |
| 2 | PASS | 21.6K | 1.10M | 4.4K | 334 | 1.12M | $0.80 | 5.1m | 0.9 |
| 3 | PASS | 9.4K | 768.4K | 2.2K | 289 | 780.3K | $0.48 | 2.1m | 4.5 |
| 4 | PASS | 20.5K | 2.14M | 3.6K | 1.5K | 2.17M | $1.22 | 4.1m | 0.1 |
| 5 | PASS | 10.2K | 1.54M | 2.6K | 429 | 1.55M | $0.82 | 2.6m | 0.8 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 59.6K | 8.33M | 10.3K | 3.7K | 8.40M | $4.37 | 17.4m | 0.0 |
| 8 | PASS | 17.1K | 3.41M | 3.8K | 1.1K | 3.43M | $1.70 | 4.2m | 0.0 |
| 9 | PASS | 25.9K | 5.12M | 5.7K | 2.6K | 5.15M | $2.59 | 5.8m | 0.0 |
| 10 | PASS | 13.7K | 3.32M | 2.4K | 382 | 3.34M | $1.55 | 2.0m | 0.0 |
| 11 | PASS | 10.1K | 2.90M | 2.1K | 342 | 2.91M | $1.34 | 1.6m | 0.1 |
| 12 | PASS | 6.3K | 2.58M | 1.4K | 182 | 2.59M | $1.14 | 1.5m | 0.2 |
| 13 | PASS | 13.2K | 3.62M | 2.6K | 483 | 3.63M | $1.68 | 2.3m | 0.0 |
| 14 | PASS | 46.8K | 10.06M | 6.0K | 4.9K | 10.12M | $4.84 | 6.3m | 0.0 |
| 15 | PASS | 192.4K | 1.21M | 4.8K | 115 | 1.41M | $2.22 | 3.2m | 0.0 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 7.8K | 25.9K | 862 | 0 | 34.6K | $0.11 | 0.6m | 29.9 |
| 2 | PASS | 2.5K | 35.8K | 493 | 0 | 38.8K | $0.05 | 0.3m | 42.5 |
| 3 | PASS | 3.1K | 46.9K | 436 | 0 | 50.4K | $0.06 | 0.3m | 41.3 |
| 4 | PASS | 2.6K | 73.2K | 583 | 10 | 76.4K | $0.07 | 0.4m | 37.0 |
| 5 | PASS | 3.0K | 120.1K | 1.2K | 41 | 124.4K | $0.12 | 0.8m | 27.4 |
| 6 | PASS | 4.0K | 127.0K | 875 | 24 | 131.8K | $0.12 | 0.7m | 28.0 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 5.8K | 239.5K | 1.2K | 64 | 246.6K | $0.19 | 0.9m | 19.0 |
| 9 | PASS | 6.2K | 223.8K | 986 | 0 | 231.0K | $0.18 | 0.6m | 20.9 |
| 10 | PASS | 3.4K | 145.8K | 573 | 11 | 149.8K | $0.11 | 0.4m | 31.7 |
| 11 | PASS | 2.2K | 195.6K | 731 | 0 | 198.6K | $0.13 | 0.5m | 28.4 |
| 12 | PASS | 15.8K | 598.8K | 4.9K | 206 | 619.8K | $0.57 | 2.3m | 2.9 |
| 13 | PASS | 6.8K | 420.3K | 2.0K | 120 | 429.2K | $0.31 | 1.1m | 10.8 |
| 14 | PASS | 7.8K | 539.2K | 2.3K | 249 | 549.6K | $0.38 | 1.3m | 7.5 |
| 15 | PASS | 1.3K | 285.4K | 753 | 0 | 287.5K | $0.15 | 0.5m | 24.5 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 104.1K | 7.20M | 16.2K | 2.3K | 7.32M | $4.45 | 13.5m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 88.7K | 5.35M | 14.0K | 2.8K | 5.46M | $3.52 | 20.1m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 30.3K | 995.4K | 6.6K | 1.1K | 1.03M | $0.95 | 6.6m | 0.4 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 116.7K | 10.13M | 20.9K | 11.0K | 10.28M | $6.26 | 26.2m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 139.6K | 11.59M | 22.1K | 15.1K | 11.77M | $7.24 | 26.2m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 80.2K | 4.88M | 13.0K | 2.8K | 4.97M | $3.23 | 12.4m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 172.7K | 16.88M | 34.7K | 11.0K | 17.10M | $9.96 | 26.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 89.5K | 4.83M | 23.8K | 3.6K | 4.95M | $3.75 | 13.8m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 34.4K | 1.10M | 7.8K | 673 | 1.14M | $1.05 | 5.2m | 0.3 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 45.5K | 1.74M | 11.6K | 1.1K | 1.79M | $1.57 | 10.8m | 0.0 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 59.1K | 2.66M | 14.9K | 1.8K | 2.74M | $2.21 | 10.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 55.8K | 2.51M | 11.2K | 864 | 2.58M | $1.93 | 8.1m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 50.8K | 1.79M | 9.8K | 618 | 1.85M | $1.54 | 7.4m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 484.4K | 45.23M | 53.0K | 13.5K | 45.78M | $24.63 | 58.1m | 1.0 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 61.4K | 3.44M | 17.2K | 350 | 3.51M | $2.57 | 10.4m | 25.0 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 26.5K | 656.3K | 4.3K | 1.2K | 688.4K | $0.70 | 5.0m | 1.5 |
| 2 | PASS | 19.1K | 943.5K | 3.9K | 351 | 966.8K | $0.70 | 4.1m | 1.5 |
| 3 | PASS | 10.4K | 817.3K | 1.9K | 275 | 829.9K | $0.50 | 2.0m | 4.2 |
| 4 | PASS | 25.9K | 2.15M | 3.2K | 1.1K | 2.18M | $1.24 | 3.7m | 0.1 |
| 5 | PASS | 11.9K | 1.67M | 2.6K | 582 | 1.68M | $0.89 | 2.3m | 0.6 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 64.1K | 10.45M | 10.5K | 3.4K | 10.53M | $5.25 | 15.4m | 0.0 |
| 8 | PASS | 16.2K | 3.15M | 3.1K | 724 | 3.17M | $1.54 | 3.1m | 0.0 |
| 9 | PASS | 27.1K | 5.29M | 5.5K | 2.4K | 5.33M | $2.65 | 5.8m | 0.0 |
| 10 | PASS | 14.3K | 2.69M | 1.8K | 195 | 2.70M | $1.27 | 2.0m | 0.1 |
| 11 | PASS | 11.9K | 3.09M | 2.9K | 447 | 3.10M | $1.46 | 1.9m | 0.0 |
| 12 | PASS | 4.6K | 1.60M | 1.1K | 78 | 1.61M | $0.72 | 1.5m | 1.4 |
| 13 | PASS | 15.9K | 4.33M | 2.6K | 358 | 4.35M | $1.98 | 2.3m | 0.0 |
| 14 | PASS | 225.9K | 7.69M | 7.5K | 2.3K | 7.92M | $5.27 | 6.6m | 0.0 |
| 15 | PASS | 10.6K | 708.3K | 2.1K | 71 | 721.2K | $0.46 | 2.3m | 5.1 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 5.1K | 25.9K | 1.0K | 0 | 31.9K | $0.09 | 0.7m | 32.0 |
| 2 | PASS | 2.7K | 31.5K | 485 | 0 | 34.7K | $0.05 | 0.4m | 41.7 |
| 3 | PASS | 3.0K | 45.6K | 427 | 0 | 49.0K | $0.06 | 0.3m | 41.0 |
| 4 | PASS | 1.6K | 56.3K | 504 | 0 | 58.4K | $0.06 | 0.4m | 41.5 |
| 5 | PASS | 2.6K | 119.4K | 1.3K | 11 | 123.3K | $0.12 | 0.8m | 27.6 |
| 6 | PASS | 4.6K | 120.7K | 931 | 24 | 126.2K | $0.12 | 0.6m | 27.5 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 6.0K | 253.2K | 1.2K | 42 | 260.5K | $0.20 | 0.8m | 18.5 |
| 9 | PASS | 5.5K | 285.3K | 1.2K | 0 | 292.0K | $0.21 | 0.8m | 17.9 |
| 10 | PASS | 2.2K | 189.1K | 654 | 0 | 191.9K | $0.12 | 0.4m | 29.4 |
| 11 | PASS | 1.9K | 200.2K | 722 | 0 | 202.9K | $0.12 | 0.5m | 28.4 |
| 12 | PASS | 12.4K | 630.2K | 4.5K | 109 | 647.2K | $0.54 | 2.2m | 3.4 |
| 13 | PASS | 6.3K | 553.7K | 1.9K | 99 | 562.0K | $0.35 | 1.2m | 8.6 |
| 14 | PASS | 6.2K | 625.3K | 1.6K | 65 | 633.2K | $0.37 | 1.1m | 8.0 |
| 15 | PASS | 1.2K | 298.8K | 746 | 0 | 300.7K | $0.16 | 0.5m | 24.2 |
