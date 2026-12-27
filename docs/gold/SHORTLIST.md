# GOLD frozen suite

**Frozen 2026-10-15, refreshed 2026-12-27.** The manifest is
[`configs/suites/gold.txt`](../../configs/suites/gold.txt): 15 one-shots and three
sequences. Published results up to 2026-12-27 used the October suite
([docs/GOLD.md](../GOLD.md#results)); the reasons for each change are in
[Refresh of 2026-12-27](../GOLD.md#refresh-of-2026-12-27).

## One-shots

- `oneshot/js/vue_vapor_transition_slots`
- `oneshot/js/vue_vapor_select_sync`
- `oneshot/js/vue_vapor_group_slot_rows`
- `oneshot/js/svelte_state_eager_outgoing`
- `oneshot/cpp/duckdb_sql_export_sources`
- `oneshot/cpp/duckdb_parquet_bound_schema`
- `oneshot/python/mypy_two_phase_sequential`
- `oneshot/python/mypy_two_sided_inference`
- `oneshot/python/polars_sql_aggregate_groups`
- `oneshot/python/pydantic_deque_schema`
- `oneshot/python/pydantic_json_model_fields`
- `oneshot/rust/wasmtime_component_exceptions`
- `oneshot/rust/nushell_record_commands`
- `oneshot/rust/nushell_stream_in`
- `oneshot/rust/tokio_event_loop`

## Long sequences

- `longrun/cpp/duckdb` — 15 turns; turn 6 is unscored.
- `longrun/js/streamdown` — 15 turns; turn 2 is unscored.
- `longrun/js/eslint_fixes` — 14 turns, all scored.

## Removed on 2026-12-27

Passed in all 20 published `gpt-6.3-astra` runs: `react_hidden_hydration_hang`,
`cargo_locked_prerelease`, `nushell_finally_unwind`,
`wasmtime_sync_lower_async_entry` and the sequence `longrun/js/eslint`.

## Dropped at calibration in October 2026

Light all-pass items below the heavy-work bar:
`aiohttp_paused_content_eof`,
`carbon_period_end_sync`, `symfony_jsonpath_singular`,
`dbal_sqlite_alter_preserves_constraints`, `commonmark_fence_tabs`,
`poetry_show_outdated_explicit_source`, `cpphttplib_query_verbatim`,
`redis_acl_effective_keys`, `yamlcpp_binary_emit_styles`,
`undici_async_mock_reply`, and `fastify_query_method`.

`guzzle_cookie_prefixes` was not frozen; all available samples predated its
harness repair and are void.
