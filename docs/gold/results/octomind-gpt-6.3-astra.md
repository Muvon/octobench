# GOLD rounds — octomind gpt-6.3-astra

_Generated 2026-12-23 11:05Z by `scripts/gold_rounds_report.py`; do not hand-edit._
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
| r1 | 11/13 | 27/28 | 2 | 2.19M | 58.48M | 223.7K | 22.3K | 60.92M | $51.07 | 200.9m | 4.6 |
| r2 | 11/13 | 28/28 | 2 | 2.29M | 62.32M | 228.6K | 25.7K | 64.86M | $53.66 | 231.7m | 4.7 |
| r3 | 11/13 | 28/28 | 2 | 2.20M | 60.13M | 230.2K | 26.5K | 62.58M | $52.19 | 216.1m | 4.5 |
| r4 | 11/13 | 27/28 | 2 | 2.22M | 59.92M | 222.1K | 27.3K | 62.39M | $52.01 | 205.3m | 4.8 |
| r5 | 10/13 | 27/28 | 2 | 2.27M | 62.54M | 225.0K | 25.2K | 65.06M | $53.44 | 230.0m | 4.1 |

## Across rounds

Per item: rounds passed (sequences: scored turns passed over all rounds) and the
median over rounds of total tokens, cost and agent time, and the mean efficiency score.

| Item | Passed | Median total tokens | Median cost | Median agent time | Mean eff. score |
|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | 5/5 rounds | 4.91M | $3.81 | 15.6m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | 5/5 rounds | 3.37M | $2.86 | 23.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 5/5 rounds | 1.01M | $0.99 | 4.6m | 0.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | 0/5 rounds | 4.75M | $3.80 | 15.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | 1/5 rounds | 6.50M | $4.84 | 16.7m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | 5/5 rounds | 4.48M | $3.14 | 11.2m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | 3/5 rounds | 5.15M | $4.10 | 14.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | 5/5 rounds | 2.35M | $2.24 | 8.2m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 5/5 rounds | 1.09M | $1.09 | 4.9m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 5/5 rounds | 1.12M | $1.18 | 5.8m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | 5/5 rounds | 2.32M | $2.07 | 9.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | 5/5 rounds | 1.98M | $1.70 | 6.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 5/5 rounds | 1.77M | $1.63 | 6.2m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 70/70 turns | 16.28M | $13.96 | 46.7m | 1.4 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 67/70 turns | 5.56M | $4.55 | 14.7m | 11.8 |

## Round r1 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 145.2K | 3.57M | 11.4K | 1.5K | 3.73M | $3.12 | 12.9m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 156.4K | 3.20M | 12.7K | 886 | 3.37M | $3.09 | 24.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 46.9K | 1.13M | 5.6K | 745 | 1.18M | $1.08 | 5.6m | 0.2 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 153.1K | 4.57M | 14.6K | 3.4K | 4.75M | $3.80 | 15.6m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 181.3K | 6.00M | 17.1K | 3.1K | 6.20M | $4.68 | 16.7m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 78.8K | 2.93M | 8.8K | 1.6K | 3.02M | $2.23 | 8.8m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 182.4K | 6.23M | 23.8K | 2.0K | 6.43M | $5.01 | 15.8m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 83.6K | 1.90M | 13.3K | 1.1K | 2.00M | $2.02 | 8.0m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 60.7K | 1.23M | 7.0K | 751 | 1.29M | $1.29 | 5.6m | 0.1 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 49.6K | 1.07M | 7.7K | 670 | 1.12M | $1.16 | 5.2m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 73.6K | 2.33M | 12.4K | 1.2K | 2.42M | $2.07 | 9.6m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 51.1K | 1.49M | 7.8K | 626 | 1.55M | $1.35 | 5.8m | 0.1 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 74.4K | 1.57M | 8.6K | 561 | 1.66M | $1.60 | 5.7m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 670.0K | 15.93M | 50.8K | 3.2K | 16.65M | $13.96 | 46.3m | 1.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 186.8K | 5.35M | 22.1K | 961 | 5.56M | $4.61 | 14.6m | 12.0 |

### Round r1 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 35.3K | 502.2K | 3.3K | 519 | 541.3K | $0.64 | 3.7m | 2.1 |
| 2 | PASS | 46.3K | 987.0K | 4.5K | 135 | 1.04M | $0.96 | 4.5m | 0.4 |
| 3 | PASS | 69.7K | 1.14M | 3.5K | 170 | 1.22M | $1.17 | 3.0m | 0.1 |
| 4 | PASS | 84.0K | 1.94M | 4.4K | 544 | 2.03M | $1.65 | 3.6m | 0.0 |
| 5 | PASS | 106.4K | 1.02M | 3.0K | 183 | 1.13M | $1.40 | 2.7m | 0.1 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 48.8K | 1.79M | 7.6K | 529 | 1.85M | $1.44 | 6.6m | 0.0 |
| 8 | PASS | 18.7K | 1.64M | 3.4K | 204 | 1.66M | $0.95 | 3.5m | 0.4 |
| 9 | PASS | 59.5K | 935.4K | 4.0K | 327 | 999.3K | $1.04 | 3.4m | 0.3 |
| 10 | PASS | 13.9K | 523.0K | 2.4K | 70 | 539.4K | $0.42 | 2.3m | 6.0 |
| 11 | PASS | 24.9K | 632.3K | 2.7K | 60 | 660.0K | $0.56 | 2.3m | 3.0 |
| 12 | PASS | 32.7K | 527.0K | 1.6K | 6 | 561.2K | $0.54 | 1.6m | 3.4 |
| 13 | PASS | 46.3K | 978.7K | 2.9K | 76 | 1.03M | $0.88 | 2.9m | 0.6 |
| 14 | PASS | 70.9K | 1.95M | 4.8K | 293 | 2.02M | $1.56 | 3.4m | 0.0 |
| 15 | PASS | 12.6K | 1.36M | 2.5K | 99 | 1.38M | $0.76 | 2.6m | 1.1 |

### Round r1 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 17.6K | 102.4K | 1.4K | 0 | 121.3K | $0.24 | 0.9m | 15.2 |
| 2 | PASS | 16.1K | 98.3K | 1.1K | 7 | 115.6K | $0.22 | 0.6m | 17.5 |
| 3 | PASS | 22.0K | 123.3K | 894 | 0 | 146.1K | $0.26 | 0.6m | 13.9 |
| 4 | PASS | 5.5K | 169.6K | 1.1K | 8 | 176.2K | $0.16 | 0.9m | 22.8 |
| 5 | FAIL | 9.2K | 257.7K | 1.4K | 46 | 268.3K | $0.24 | 1.1m | 15.3 |
| 6 | PASS | 11.0K | 328.5K | 1.6K | 9 | 341.1K | $0.29 | 1.1m | 11.9 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 16.3K | 358.3K | 1.7K | 120 | 376.4K | $0.35 | 1.1m | 8.6 |
| 9 | PASS | 8.9K | 487.4K | 1.6K | 23 | 498.0K | $0.34 | 1.0m | 9.3 |
| 10 | PASS | 5.3K | 478.2K | 1.1K | 0 | 484.5K | $0.28 | 0.8m | 12.4 |
| 11 | PASS | 8.3K | 424.7K | 1.1K | 0 | 434.1K | $0.28 | 0.8m | 12.3 |
| 12 | PASS | 18.5K | 1.27M | 3.9K | 487 | 1.30M | $0.84 | 2.2m | 0.8 |
| 13 | PASS | 9.7K | 779.9K | 1.9K | 195 | 791.7K | $0.48 | 1.2m | 4.5 |
| 14 | PASS | 27.4K | 311.3K | 2.3K | 51 | 341.0K | $0.44 | 1.4m | 5.6 |
| 15 | PASS | 11.0K | 159.1K | 1.1K | 15 | 171.3K | $0.20 | 1.0m | 18.4 |

## Round r2 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 183.0K | 5.09M | 14.2K | 1.7K | 5.28M | $4.15 | 42.6m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 92.5K | 2.99M | 10.4K | 1.2K | 3.09M | $2.41 | 20.4m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 46.6K | 1.03M | 4.4K | 587 | 1.08M | $0.99 | 4.2m | 0.4 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 185.6K | 6.08M | 18.8K | 5.1K | 6.29M | $4.89 | 17.5m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | PASS | 189.1K | 7.15M | 17.0K | 3.3K | 7.36M | $5.20 | 18.5m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 96.0K | 5.19M | 13.5K | 3.2K | 5.30M | $3.51 | 12.2m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 152.7K | 4.97M | 19.7K | 2.1K | 5.15M | $4.10 | 14.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 88.0K | 2.08M | 14.0K | 1.2K | 2.18M | $2.15 | 8.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 49.7K | 844.5K | 6.2K | 760 | 901.0K | $1.02 | 4.8m | 0.3 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 52.0K | 1.09M | 7.2K | 700 | 1.15M | $1.18 | 5.8m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 80.5K | 2.38M | 13.6K | 963 | 2.48M | $2.18 | 10.8m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 52.9K | 1.13M | 6.2K | 446 | 1.19M | $1.15 | 5.1m | 0.2 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 72.9K | 1.84M | 9.7K | 653 | 1.92M | $1.74 | 6.7m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 764.2K | 15.25M | 50.5K | 3.2K | 16.07M | $14.44 | 46.7m | 1.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 183.9K | 5.20M | 23.1K | 723 | 5.41M | $4.55 | 14.4m | 12.4 |

### Round r2 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 39.2K | 730.9K | 4.0K | 669 | 774.8K | $0.80 | 4.9m | 0.9 |
| 2 | PASS | 51.6K | 781.5K | 2.9K | 71 | 836.1K | $0.85 | 4.1m | 0.7 |
| 3 | PASS | 67.2K | 1.06M | 2.9K | 136 | 1.13M | $1.09 | 2.1m | 0.2 |
| 4 | PASS | 91.5K | 1.93M | 3.8K | 344 | 2.02M | $1.67 | 2.8m | 0.0 |
| 5 | PASS | 135.1K | 1.29M | 3.6K | 186 | 1.43M | $1.76 | 3.1m | 0.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 87.8K | 2.26M | 8.3K | 697 | 2.35M | $1.98 | 7.7m | 0.0 |
| 8 | PASS | 33.9K | 904.9K | 3.4K | 297 | 942.6K | $0.79 | 3.5m | 1.0 |
| 9 | PASS | 38.5K | 630.4K | 4.0K | 155 | 673.1K | $0.73 | 3.2m | 1.3 |
| 10 | PASS | 12.0K | 712.7K | 2.2K | 40 | 727.0K | $0.48 | 2.3m | 4.5 |
| 11 | PASS | 22.4K | 762.2K | 2.0K | 82 | 786.7K | $0.57 | 1.7m | 2.9 |
| 12 | PASS | 30.3K | 719.9K | 1.7K | 20 | 751.9K | $0.60 | 1.6m | 2.4 |
| 13 | PASS | 43.7K | 1.26M | 3.1K | 121 | 1.31M | $0.98 | 2.8m | 0.4 |
| 14 | PASS | 95.2K | 1.51M | 5.9K | 248 | 1.61M | $1.62 | 4.1m | 0.0 |
| 15 | PASS | 15.8K | 695.3K | 2.6K | 121 | 713.8K | $0.52 | 2.8m | 3.8 |

### Round r2 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 18.6K | 104.5K | 1.3K | 12 | 124.5K | $0.25 | 0.8m | 14.7 |
| 2 | PASS | 16.3K | 100.0K | 1.0K | 7 | 117.3K | $0.21 | 0.6m | 17.8 |
| 3 | PASS | 21.1K | 121.2K | 951 | 0 | 143.3K | $0.26 | 0.7m | 14.1 |
| 4 | PASS | 5.9K | 199.9K | 1.1K | 8 | 206.9K | $0.17 | 0.7m | 21.2 |
| 5 | PASS | 9.8K | 256.2K | 1.5K | 54 | 267.5K | $0.24 | 1.0m | 14.9 |
| 6 | PASS | 9.5K | 322.4K | 1.6K | 10 | 333.5K | $0.27 | 1.0m | 12.9 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 16.0K | 567.1K | 2.2K | 144 | 585.4K | $0.45 | 1.5m | 5.2 |
| 9 | PASS | 9.3K | 423.9K | 1.4K | 0 | 434.7K | $0.30 | 0.8m | 11.1 |
| 10 | PASS | 5.2K | 407.6K | 1.0K | 0 | 413.8K | $0.25 | 0.7m | 14.6 |
| 11 | PASS | 8.9K | 425.7K | 1.2K | 0 | 435.8K | $0.29 | 0.7m | 11.8 |
| 12 | PASS | 18.6K | 1.10M | 3.8K | 257 | 1.12M | $0.76 | 2.2m | 1.1 |
| 13 | PASS | 27.7K | 753.5K | 2.4K | 211 | 783.9K | $0.64 | 1.4m | 2.1 |
| 14 | PASS | 10.6K | 193.7K | 2.2K | 20 | 206.5K | $0.25 | 1.4m | 14.0 |
| 15 | PASS | 6.4K | 224.5K | 1.4K | 0 | 232.3K | $0.20 | 0.9m | 18.4 |

## Round r3 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 160.3K | 4.73M | 13.8K | 1.7K | 4.91M | $3.81 | 15.8m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 126.5K | 2.91M | 10.5K | 840 | 3.05M | $2.64 | 23.5m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 45.9K | 962.5K | 5.1K | 772 | 1.01M | $0.99 | 5.0m | 0.4 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 139.8K | 4.14M | 14.3K | 3.2K | 4.30M | $3.49 | 13.8m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 222.0K | 8.02M | 19.7K | 4.5K | 8.26M | $5.98 | 20.7m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 90.8K | 4.37M | 12.8K | 3.6K | 4.48M | $3.14 | 11.2m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 148.3K | 3.61M | 18.5K | 1.6K | 3.78M | $3.46 | 12.7m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 83.3K | 2.67M | 15.1K | 1.7K | 2.77M | $2.42 | 10.7m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 54.0K | 1.06M | 6.4K | 858 | 1.12M | $1.15 | 4.9m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 59.9K | 1.03M | 8.1K | 1.0K | 1.10M | $1.26 | 6.2m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 75.6K | 2.23M | 13.1K | 1.1K | 2.32M | $2.07 | 9.1m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 69.0K | 2.91M | 10.9K | 728 | 2.99M | $2.18 | 9.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 76.7K | 1.81M | 9.1K | 497 | 1.89M | $1.72 | 6.2m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 664.5K | 14.50M | 49.8K | 3.8K | 15.22M | $13.34 | 51.8m | 1.4 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 14/14 turns | 181.8K | 5.19M | 23.0K | 647 | 5.39M | $4.53 | 14.7m | 11.7 |

### Round r3 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 40.2K | 753.0K | 3.6K | 1.3K | 798.1K | $0.82 | 5.9m | 0.8 |
| 2 | PASS | 60.3K | 871.0K | 3.3K | 75 | 934.8K | $0.97 | 4.1m | 0.4 |
| 3 | PASS | 69.0K | 1.28M | 3.6K | 86 | 1.35M | $1.22 | 2.8m | 0.1 |
| 4 | PASS | 107.1K | 1.47M | 4.7K | 324 | 1.59M | $1.66 | 4.4m | 0.0 |
| 5 | PASS | 27.6K | 450.7K | 2.6K | 87 | 481.0K | $0.51 | 2.8m | 3.9 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 48.0K | 2.18M | 7.3K | 739 | 2.24M | $1.58 | 7.8m | 0.0 |
| 8 | PASS | 26.7K | 1.43M | 3.4K | 315 | 1.46M | $0.94 | 4.0m | 0.4 |
| 9 | PASS | 33.3K | 648.9K | 4.3K | 254 | 686.7K | $0.71 | 3.8m | 1.4 |
| 10 | PASS | 15.7K | 663.5K | 2.3K | 56 | 681.5K | $0.49 | 2.6m | 4.4 |
| 11 | PASS | 29.6K | 965.2K | 2.7K | 59 | 997.6K | $0.74 | 2.2m | 1.2 |
| 12 | PASS | 36.8K | 650.6K | 1.5K | 16 | 689.0K | $0.62 | 1.6m | 2.2 |
| 13 | PASS | 53.6K | 1.30M | 3.5K | 152 | 1.35M | $1.10 | 3.3m | 0.2 |
| 14 | PASS | 102.6K | 1.18M | 4.6K | 282 | 1.29M | $1.50 | 3.8m | 0.0 |
| 15 | PASS | 14.1K | 650.5K | 2.5K | 79 | 667.2K | $0.48 | 2.7m | 4.6 |

### Round r3 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 19.1K | 123.4K | 1.5K | 0 | 143.9K | $0.26 | 1.0m | 13.5 |
| 2 | PASS | 15.9K | 100.1K | 905 | 0 | 116.9K | $0.21 | 0.5m | 18.7 |
| 3 | PASS | 21.3K | 122.4K | 914 | 0 | 144.6K | $0.26 | 0.6m | 14.1 |
| 4 | PASS | 6.2K | 202.5K | 1.1K | 0 | 209.8K | $0.18 | 0.8m | 20.6 |
| 5 | PASS | 10.3K | 299.8K | 1.7K | 56 | 311.8K | $0.27 | 1.0m | 12.8 |
| 6 | PASS | 11.0K | 332.5K | 1.5K | 19 | 345.0K | $0.29 | 1.3m | 12.0 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 18.1K | 422.0K | 2.1K | 112 | 442.3K | $0.41 | 1.3m | 6.6 |
| 9 | PASS | 8.9K | 505.3K | 1.6K | 8 | 515.9K | $0.34 | 1.0m | 9.0 |
| 10 | PASS | 6.3K | 426.6K | 1.1K | 0 | 434.0K | $0.27 | 0.9m | 13.0 |
| 11 | PASS | 9.3K | 441.8K | 1.2K | 0 | 452.3K | $0.30 | 0.8m | 11.2 |
| 12 | PASS | 16.8K | 1.03M | 3.5K | 204 | 1.05M | $0.70 | 2.0m | 1.5 |
| 13 | PASS | 9.3K | 787.5K | 2.2K | 209 | 799.1K | $0.49 | 1.3m | 4.3 |
| 14 | PASS | 20.8K | 180.8K | 2.4K | 26 | 204.0K | $0.34 | 1.4m | 9.0 |
| 15 | PASS | 8.5K | 207.3K | 1.3K | 13 | 217.1K | $0.21 | 0.8m | 17.7 |

## Round r4 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 144.0K | 3.33M | 11.7K | 1.6K | 3.48M | $3.04 | 15.0m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 124.6K | 3.32M | 11.4K | 1.6K | 3.45M | $2.86 | 23.8m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 43.9K | 722.6K | 3.8K | 381 | 770.7K | $0.81 | 4.6m | 0.9 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 187.9K | 5.94M | 17.6K | 5.2K | 6.15M | $4.81 | 16.2m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 189.5K | 6.29M | 16.8K | 3.0K | 6.50M | $4.84 | 16.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 123.2K | 4.54M | 12.3K | 4.2K | 4.68M | $3.48 | 13.7m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | PASS | 137.3K | 4.35M | 19.8K | 2.6K | 4.51M | $3.75 | 13.2m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 93.5K | 2.24M | 13.4K | 1.4K | 2.35M | $2.24 | 8.2m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 50.7K | 1.04M | 6.0K | 544 | 1.09M | $1.09 | 5.1m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 56.6K | 1.09M | 7.3K | 899 | 1.15M | $1.23 | 6.3m | 0.1 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 75.4K | 2.14M | 12.5K | 861 | 2.23M | $2.00 | 10.0m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 68.8K | 2.17M | 8.9K | 722 | 2.24M | $1.80 | 6.9m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 67.3K | 1.67M | 9.9K | 504 | 1.74M | $1.63 | 6.0m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 698.2K | 15.53M | 48.7K | 3.0K | 16.28M | $13.95 | 45.2m | 1.5 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 161.7K | 5.57M | 21.8K | 850 | 5.75M | $4.48 | 14.7m | 12.4 |

### Round r4 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 41.3K | 790.0K | 5.3K | 722 | 837.4K | $0.89 | 4.4m | 0.6 |
| 2 | PASS | 56.8K | 1.21M | 4.4K | 79 | 1.27M | $1.12 | 5.0m | 0.2 |
| 3 | PASS | 79.2K | 1.18M | 3.2K | 126 | 1.26M | $1.24 | 2.8m | 0.1 |
| 4 | PASS | 106.4K | 2.39M | 4.7K | 591 | 2.50M | $2.03 | 3.9m | 0.0 |
| 5 | PASS | 25.8K | 397.4K | 2.3K | 39 | 425.5K | $0.46 | 2.3m | 5.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 41.9K | 1.70M | 6.4K | 437 | 1.75M | $1.30 | 5.5m | 0.1 |
| 8 | PASS | 17.4K | 1.31M | 3.2K | 143 | 1.33M | $0.80 | 3.0m | 0.9 |
| 9 | PASS | 54.5K | 1.45M | 3.9K | 313 | 1.51M | $1.20 | 3.7m | 0.1 |
| 10 | PASS | 14.7K | 413.2K | 2.1K | 46 | 430.0K | $0.37 | 2.4m | 7.8 |
| 11 | PASS | 36.8K | 509.9K | 2.1K | 36 | 548.8K | $0.59 | 1.7m | 2.7 |
| 12 | PASS | 53.4K | 402.6K | 1.4K | 10 | 457.5K | $0.65 | 1.5m | 1.9 |
| 13 | PASS | 58.7K | 826.3K | 2.7K | 87 | 887.8K | $0.92 | 2.8m | 0.5 |
| 14 | PASS | 83.6K | 1.97M | 4.1K | 273 | 2.06M | $1.64 | 3.3m | 0.0 |
| 15 | PASS | 27.8K | 989.6K | 2.8K | 136 | 1.02M | $0.75 | 2.9m | 1.2 |

### Round r4 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 18.8K | 107.7K | 1.3K | 0 | 127.9K | $0.25 | 0.9m | 14.5 |
| 2 | PASS | 15.7K | 123.1K | 1.1K | 0 | 139.9K | $0.22 | 0.7m | 16.9 |
| 3 | PASS | 19.8K | 116.3K | 932 | 7 | 137.1K | $0.24 | 0.7m | 15.1 |
| 4 | PASS | 6.1K | 225.5K | 1.4K | 0 | 233.0K | $0.20 | 1.0m | 18.6 |
| 5 | FAIL | 10.3K | 283.8K | 1.4K | 94 | 295.6K | $0.26 | 1.0m | 13.8 |
| 6 | PASS | 9.6K | 317.6K | 1.5K | 8 | 328.7K | $0.27 | 1.2m | 13.2 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 15.1K | 500.6K | 2.0K | 203 | 517.9K | $0.41 | 1.3m | 6.3 |
| 9 | PASS | 7.9K | 406.5K | 1.4K | 6 | 415.9K | $0.29 | 1.0m | 11.9 |
| 10 | PASS | 4.4K | 321.7K | 887 | 0 | 327.0K | $0.20 | 0.7m | 18.5 |
| 11 | PASS | 7.8K | 402.2K | 1.0K | 7 | 410.9K | $0.27 | 0.7m | 13.4 |
| 12 | PASS | 14.7K | 1.02M | 3.5K | 242 | 1.04M | $0.68 | 2.2m | 1.6 |
| 13 | PASS | 10.1K | 722.8K | 1.7K | 166 | 734.8K | $0.45 | 1.1m | 5.3 |
| 14 | PASS | 11.4K | 914.3K | 2.5K | 97 | 928.3K | $0.57 | 1.6m | 2.9 |
| 15 | PASS | 9.9K | 107.1K | 1.1K | 20 | 118.2K | $0.17 | 0.7m | 21.2 |

## Round r5 — per item

| Item | Verdict | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| [`cpp_duckdb_parquet_bound_schema`](../../../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | PASS | 158.9K | 5.56M | 13.6K | 2.5K | 5.74M | $4.16 | 15.6m | 0.0 |
| [`cpp_duckdb_sql_export_sources`](../../../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | PASS | 148.9K | 3.98M | 13.3K | 2.2K | 4.14M | $3.41 | 51.2m | 0.0 |
| [`dev3_js_react_hidden_hydration_hang`](../../../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | PASS | 37.9K | 406.1K | 2.5K | 239 | 446.8K | $0.58 | 2.1m | 2.8 |
| [`js_vue_vapor_select_sync`](../../../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | FAIL | 142.2K | 3.68M | 13.0K | 3.0K | 3.84M | $3.27 | 11.4m | 0.0 |
| [`js_vue_vapor_transition_slots`](../../../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | FAIL | 170.5K | 4.69M | 14.5K | 2.9K | 4.87M | $3.95 | 13.4m | 0.0 |
| [`python_mypy_two_phase_sequential`](../../../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | PASS | 94.6K | 3.99M | 10.6K | 2.5K | 4.10M | $2.88 | 10.3m | 0.0 |
| [`python_polars_sql_aggregate_groups`](../../../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | FAIL | 180.7K | 7.03M | 26.1K | 2.8K | 7.24M | $5.44 | 18.0m | 0.0 |
| [`python_pydantic_deque_schema`](../../../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | PASS | 91.3K | 2.42M | 13.6K | 1.3K | 2.53M | $2.31 | 9.1m | 0.0 |
| [`rust_cargo_locked_prerelease`](../../../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | PASS | 53.9K | 1.03M | 5.3K | 711 | 1.09M | $1.09 | 4.7m | 0.2 |
| [`rust_nushell_finally_unwind`](../../../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | PASS | 51.5K | 1.05M | 7.1K | 684 | 1.11M | $1.15 | 5.2m | 0.2 |
| [`rust_nushell_record_commands`](../../../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | PASS | 72.1K | 2.12M | 11.7K | 771 | 2.20M | $1.93 | 9.1m | 0.0 |
| [`rust_wasmtime_component_exceptions`](../../../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | PASS | 65.4K | 1.90M | 9.4K | 823 | 1.98M | $1.70 | 6.7m | 0.0 |
| [`rust_wasmtime_sync_lower_async_entry`](../../../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | PASS | 73.7K | 1.69M | 8.3K | 385 | 1.77M | $1.62 | 6.7m | 0.0 |
| [`longrun_cpp_duckdb_optimizer`](../../../cases/dev/longrun/cpp/duckdb/sequence.yaml) | 14/14 turns | 733.4K | 16.75M | 54.4K | 3.6K | 17.54M | $14.97 | 52.0m | 1.3 |
| [`longrun_js_eslint_rules`](../../../cases/dev/longrun/js/eslint/sequence.yaml) | 13/14 turns | 190.5K | 6.26M | 21.8K | 822 | 6.47M | $4.99 | 14.7m | 10.5 |

### Round r5 — `longrun_cpp_duckdb_optimizer` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 36.5K | 624.6K | 3.8K | 614 | 665.6K | $0.72 | 3.9m | 1.4 |
| 2 | PASS | 49.7K | 988.8K | 4.2K | 133 | 1.04M | $0.97 | 5.1m | 0.4 |
| 3 | PASS | 74.2K | 1.44M | 3.8K | 110 | 1.52M | $1.33 | 3.4m | 0.1 |
| 4 | PASS | 91.5K | 2.27M | 5.2K | 687 | 2.37M | $1.88 | 4.5m | 0.0 |
| 5 | PASS | 121.2K | 1.56M | 4.2K | 98 | 1.68M | $1.78 | 3.8m | 0.0 |
| 6 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 7 | PASS | 48.1K | 2.07M | 7.6K | 529 | 2.13M | $1.55 | 6.7m | 0.0 |
| 8 | PASS | 15.0K | 994.6K | 2.5K | 188 | 1.01M | $0.63 | 2.4m | 2.1 |
| 9 | PASS | 62.6K | 1.51M | 5.4K | 513 | 1.58M | $1.35 | 5.0m | 0.1 |
| 10 | PASS | 12.4K | 625.5K | 2.6K | 50 | 640.5K | $0.46 | 2.6m | 5.1 |
| 11 | PASS | 23.9K | 825.8K | 2.5K | 90 | 852.4K | $0.63 | 2.4m | 2.1 |
| 12 | PASS | 32.6K | 574.3K | 1.8K | 17 | 608.7K | $0.57 | 2.1m | 3.0 |
| 13 | PASS | 46.5K | 905.3K | 2.8K | 63 | 954.6K | $0.85 | 3.0m | 0.7 |
| 14 | PASS | 104.9K | 1.63M | 5.1K | 331 | 1.74M | $1.73 | 4.2m | 0.0 |
| 15 | PASS | 14.3K | 732.8K | 2.8K | 157 | 750.0K | $0.53 | 2.9m | 3.6 |

### Round r5 — `longrun_js_eslint_rules` turns

| Turn | Status | Fresh input | Cache read | Output | Reasoning | Total tokens | Cost | Agent time | Eff. score |
|---|---|---|---|---|---|---|---|---|---|
| 1 | PASS | 20.5K | 118.8K | 1.3K | 0 | 140.7K | $0.27 | 0.9m | 13.2 |
| 2 | PASS | 17.9K | 134.4K | 948 | 7 | 153.3K | $0.24 | 0.7m | 15.4 |
| 3 | PASS | 23.6K | 162.7K | 893 | 0 | 187.2K | $0.29 | 0.7m | 11.9 |
| 4 | PASS | 5.5K | 215.1K | 965 | 0 | 221.5K | $0.17 | 0.7m | 21.6 |
| 5 | FAIL | 10.2K | 314.3K | 1.5K | 74 | 326.1K | $0.27 | 1.0m | 12.8 |
| 6 | PASS | 11.3K | 402.6K | 1.4K | 8 | 415.3K | $0.31 | 1.1m | 10.5 |
| 7 | unscored (gold applied) | — | — | — | — | — | — | — | — |
| 8 | PASS | 17.9K | 501.9K | 2.0K | 98 | 521.9K | $0.43 | 1.3m | 5.7 |
| 9 | PASS | 8.5K | 523.9K | 1.4K | 10 | 533.8K | $0.34 | 0.9m | 9.2 |
| 10 | PASS | 3.7K | 433.5K | 927 | 0 | 438.1K | $0.25 | 0.8m | 14.8 |
| 11 | PASS | 7.8K | 445.1K | 1.0K | 0 | 453.9K | $0.28 | 0.7m | 12.3 |
| 12 | PASS | 16.7K | 952.8K | 3.2K | 203 | 972.9K | $0.66 | 1.8m | 1.9 |
| 13 | PASS | 9.8K | 794.5K | 1.8K | 129 | 806.2K | $0.48 | 1.2m | 4.6 |
| 14 | PASS | 13.1K | 1.11M | 3.0K | 264 | 1.13M | $0.69 | 2.0m | 1.6 |
| 15 | PASS | 24.0K | 143.7K | 1.3K | 29 | 169.1K | $0.31 | 0.9m | 10.8 |
