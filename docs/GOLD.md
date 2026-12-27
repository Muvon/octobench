# GOLD

GOLD is octobench's frozen heavy-work suite for comparing AI coding clients on
the same model. Every client uses the same model and settings with its own
shipped system prompt. The reported dimensions stay separate:

- solve rate: whether the client's implementation passes objective validation;
- token efficiency: how many model tokens the client spends on the work; and
- speed: agent wall-clock time.

The suite is designed to expose differences in client navigation, tool use,
context handling, and verification on substantial repository work. It is not a
model comparison. The current suite contains 15 one-shots and three
sequences of 14 or 15 turns. It was frozen on 2026-10-15 and
[refreshed on 2026-12-27](#refresh-of-2026-12-27).

## Results

The aggregate table is published in the GOLD section of
[BENCHMARK.md](../BENCHMARK.md); each column's per-round record, with every
item linked to its case, is under [docs/gold/results/](gold/results/). Every
column below ran the October suite of 13 one-shots and two sequences.

| Column | Rounds | Per-round record |
|---|---|---|
| codex gpt-6.1-sol | 5 (2026-11-08 – 2026-11-10) | [codex-gpt-6.1-sol.md](gold/results/codex-gpt-6.1-sol.md) |
| octomind gpt-6.1-sol | 5 (2026-11-08 – 2026-11-10) | [octomind-gpt-6.1-sol.md](gold/results/octomind-gpt-6.1-sol.md) |
| codex gpt-6.2-astra | 5 (2026-11-30 – 2026-12-01) | [codex-gpt-6.2-astra.md](gold/results/codex-gpt-6.2-astra.md) |
| octomind gpt-6.2-astra | 5 (2026-11-30 – 2026-12-01) | [octomind-gpt-6.2-astra.md](gold/results/octomind-gpt-6.2-astra.md) |
| octomind gpt-6.3-astra | 5 (2026-12-21 – 2026-12-23; ESLint 2026-12-27) | [octomind-gpt-6.3-astra.md](gold/results/octomind-gpt-6.3-astra.md) |
| freehand gpt-6.3-astra | 5 (2026-12-21 – 2026-12-23; ESLint 2026-12-27) | [freehand-gpt-6.3-astra.md](gold/results/freehand-gpt-6.3-astra.md) |
| pi gpt-6.3-astra | 5 (2026-12-23 – 2026-12-27) | [pi-gpt-6.3-astra.md](gold/results/pi-gpt-6.3-astra.md) |
| codex gpt-6.3-astra | 5 (2026-12-23 – 2026-12-27) | [codex-gpt-6.3-astra.md](gold/results/codex-gpt-6.3-astra.md) |


## MiniMax M3.1 Flash paired campaign

Each client runs native Code Mode with its own tools. Only Octomind
configures octofs. The two pairs run sequentially on `dev` so the pairing
driver can give each client six dedicated cores.

```sh
ssh dev 'zsh -ic "zsh -s"' <<'SH'
set -e
cd /home/box/work/muvon/octobench
export GOLD_IMAGE=octobench-agent:gold35
export OCTOBENCH_NATIVE_CODE_MODE=1
export OCTOBENCH_OPENCODE_BIN="$HOME/.cache/octobench/bin/opencode-2.4.2"
bash ~/bin/gold_paired.sh gold minimax-m3.1-flash 5 gold-paired-octomind-opencode octomind opencode
bash ~/bin/gold_paired.sh gold minimax-m3.1-flash 5 gold-paired-codex-pi codex pi
SH
```

Five rounds per pair cover every one-shot and every uncapped sequence of the suite.
The image pins Octomind 0.73.2, Codex 0.172.0, and Pi 1.6.1. The dev launcher
uses OpenCode 2.4.2 for native Code Mode. All four request medium reasoning on OpenRouter.
Codex uses Responses, and the other three use Chat Completions.

## Refresh of 2026-12-27

The suite grew from 13 one-shots and two sequences to 15 one-shots and three
sequences. Results published before this date used the October suite and are not
combined or compared with results from the new one.

Removed items passed in all 20 published `gpt-6.3-astra` runs (Codex, Pi,
Octomind and Freehand, five rounds each), so they no longer separated clients by
solve rate. The one-shots also averaged less than the 2M-token bar:

| Removed item | Mean tokens per run |
|---|---|
| [`react_hidden_hydration_hang`](../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | 0.57M |
| [`cargo_locked_prerelease`](../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | 1.21M |
| [`nushell_finally_unwind`](../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | 1.58M |
| [`wasmtime_sync_lower_async_entry`](../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | 1.65M |
| [`eslint`](../cases/dev/longrun/js/eslint/sequence.yaml), 14 scored turns | 4.05M |

New items were merged between 2026-10-23 and 2026-12-25, after the 2026-05-18
knowledge cutoff of `gpt-6.3-astra`. Each one passed the four gates listed under
[Selection and admission](#selection-and-admission-in-october-2026). The
calibration runs used Codex with `gpt-6.3-astra`; they are selection evidence, not
results. Octomind has not run the new items yet.

| New item | Language | Upstream PR | Merged | Codex calibration |
|---|---|---|---|---|
| [`vue_vapor_group_slot_rows`](../cases/dev/oneshot/js/vue_vapor_group_slot_rows/case.yaml) | JavaScript | [vuejs/core#16834](https://github.com/vuejs/core/pull/16834) | 2026-12-25 | FAIL 5.1M |
| [`svelte_state_eager_outgoing`](../cases/dev/oneshot/js/svelte_state_eager_outgoing/case.yaml) | JavaScript | [sveltejs/svelte#19732](https://github.com/sveltejs/svelte/pull/19732) | 2026-12-16 | FAIL 4.0M; FAIL 2.3M |
| [`mypy_two_sided_inference`](../cases/dev/oneshot/python/mypy_two_sided_inference/case.yaml) | Python | [python/mypy#22286](https://github.com/python/mypy/pull/22286) | 2026-11-04 | FAIL 3.4M; FAIL 3.7M |
| [`pydantic_json_model_fields`](../cases/dev/oneshot/python/pydantic_json_model_fields/case.yaml) | Python | [pydantic/pydantic#13275](https://github.com/pydantic/pydantic/pull/13275) | 2026-10-27 | FAIL 1.5M; FAIL 1.9M |
| [`nushell_stream_in`](../cases/dev/oneshot/rust/nushell_stream_in/case.yaml) | Rust | [nushell/nushell#19676](https://github.com/nushell/nushell/pull/19676) | 2026-12-03 | PASS 7.0M |
| [`tokio_event_loop`](../cases/dev/oneshot/rust/tokio_event_loop/case.yaml) | Rust | [tokio-rs/tokio#8479](https://github.com/tokio-rs/tokio/pull/8479) | 2026-12-19 | PASS 6.4M |
| [`streamdown`](../cases/dev/longrun/js/streamdown/sequence.yaml), 15 turns | TypeScript | vercel/streamdown, 15 pull requests listed in the sequence | 2026-12-07 – 2026-12-22 | 13/14 scored turns 26.7M |
| [`eslint_fixes`](../cases/dev/longrun/js/eslint_fixes/sequence.yaml), 14 turns | JavaScript | eslint/eslint, 14 pull requests listed in the sequence | 2026-10-23 – 2026-12-16 | 13/14 turns 22.7M |

Every failure in the table is a miss of behaviour the instruction states. One
earlier `tokio_event_loop` run is void: it failed on a rounding rule the
instruction did not state, which was then added. The `eslint_fixes` count
corrects turn 12: the client's change passed the upstream tests, but the harness
recorded a failure because the sequence listed a directory as a test path. That
listing is fixed. After the calibration runs, test files that measure wall time
were also removed from the affected `streamdown` turns, and both sequences were
proven again.

## Selection and admission in October 2026

Every item comes from real, merged, human-authored upstream work. The 11
one-shots mined for this suite were merged between 2026-09-08 and 2026-10-12;
`react_hidden_hydration_hang` (merged 2026-07-28) and both sequences (merged
2026-07-03 – 2026-08-20) were carried over from earlier cases. All of it was
merged after the 2026-04-30 knowledge cutoff of `gpt-6.1-sol` and
`gpt-6-astra`. Changes whose authors disclosed AI-generated implementation or
tests were excluded. The prompts preserve three realistic levels of detail:
acceptance specifications, issue reports, and short maintainer requests.

Only the maintainers' own upstream tests judge a solution. Those tests are
restored byte-for-byte from the gold commit and are never edited for GOLD. Each
item passed all of these gates:

1. the base source failed and the gold source passed three consecutive times
   (`VERIFY_REPEAT=3`);
2. an alignment audit traced every executed assertion to the instruction or a
   visible repository convention;
3. a core-coverage check showed that a plausible fix missing the main behavior
   still fails; and
4. validation was hardened by restoring test-runner and harness files from the
   gold commit and cleaning the relevant test directories, so agent changes
   cannot manufacture a pass.

Candidates were then calibrated on the current `gpt-6.1-sol` tier with both
Codex and Octomind. An item was retained when it was heavy (roughly 2M or more
tokens per run after pooling valid samples across clients) or consistently hard
because a client missed a stated rule. Tool-call counts were not used: the two
clients expose tools at different granularities.

Light all-pass items dropped at calibration were
`aiohttp_paused_content_eof`,
`carbon_period_end_sync`, `symfony_jsonpath_singular`,
`dbal_sqlite_alter_preserves_constraints`, `commonmark_fence_tabs`,
`poetry_show_outdated_explicit_source`, `cpphttplib_query_verbatim`,
`redis_acl_effective_keys`, `yamlcpp_binary_emit_styles`,
`undici_async_mock_reply`, and `fastify_query_method`.

`react_hidden_hydration_hang` is also light and always passed, but was kept as
the suite's React item: React is too widely used to leave out of the
JavaScript core.

## Frozen items

This is the October 2026 selection record. The five items removed in the
[December refresh](#refresh-of-2026-12-27) stay listed because published results
link to them.

Calibration cells show `verdict tokens`, with tokens in millions. Multiple
entries are repeat samples. These are selection runs, not baseline results.
The final check is one Codex `gpt-6.1-sol` run of every item under the frozen
instructions, harness and image (`octobench-agent:gold7`) on 2026-10-16.

| Item | Language | Upstream PR | Prompt style | Codex calibration | Octomind calibration | Codex final check |
|---|---|---|---|---|---|---|
| [`vue_vapor_transition_slots`](../cases/dev/oneshot/js/vue_vapor_transition_slots/case.yaml) | JavaScript | [vuejs/core#15758](https://github.com/vuejs/core/pull/15758) | issue report | FAIL 9.59M | FAIL 10.12M | FAIL 11.85M |
| [`vue_vapor_select_sync`](../cases/dev/oneshot/js/vue_vapor_select_sync/case.yaml) | JavaScript | [vuejs/core#15827](https://github.com/vuejs/core/pull/15827) | acceptance spec | FAIL 5.86M | FAIL 6.15M | FAIL 7.83M |
| [`react_hidden_hydration_hang`](../cases/dev/oneshot/js/react_hidden_hydration_hang/case.yaml) | JavaScript | [facebook/react#37135](https://github.com/facebook/react/pull/37135) | short maintainer request | PASS 0.78M; PASS 3.22M | PASS 1.46M; PASS 0.99M | PASS 2.22M |
| [`duckdb_sql_export_sources`](../cases/dev/oneshot/cpp/duckdb_sql_export_sources/case.yaml) | C++ | [duckdb/duckdb#26843](https://github.com/duckdb/duckdb/pull/26843) | acceptance spec | FAIL 9.94M | TIMEOUT 3.82M | PASS 8.90M |
| [`duckdb_parquet_bound_schema`](../cases/dev/oneshot/cpp/duckdb_parquet_bound_schema/case.yaml) | C++ | [duckdb/duckdb#26827](https://github.com/duckdb/duckdb/pull/26827) | acceptance spec | PASS 8.84M | FAIL 4.15M | FAIL 9.39M |
| [`mypy_two_phase_sequential`](../cases/dev/oneshot/python/mypy_two_phase_sequential/case.yaml) | Python | [python/mypy#21973](https://github.com/python/mypy/pull/21973) | issue report | PASS 3.77M | FAIL 2.23M | PASS 2.43M |
| [`polars_sql_aggregate_groups`](../cases/dev/oneshot/python/polars_sql_aggregate_groups/case.yaml) | Python | [pola-rs/polars#29754](https://github.com/pola-rs/polars/pull/29754) | acceptance spec | FAIL 6.12M | FAIL 4.83M | FAIL 8.57M |
| [`pydantic_deque_schema`](../cases/dev/oneshot/python/pydantic_deque_schema/case.yaml) | Python | [pydantic/pydantic#13757](https://github.com/pydantic/pydantic/pull/13757) | acceptance spec | PASS 2.10M; PASS 1.68M | PASS 1.84M | PASS 3.21M |
| [`wasmtime_sync_lower_async_entry`](../cases/dev/oneshot/rust/wasmtime_sync_lower_async_entry/case.yaml) | Rust | [bytecodealliance/wasmtime#14574](https://github.com/bytecodealliance/wasmtime/pull/14574) | issue report | PASS 3.59M | PASS 3.11M | PASS 3.83M |
| [`wasmtime_component_exceptions`](../cases/dev/oneshot/rust/wasmtime_component_exceptions/case.yaml) | Rust | [bytecodealliance/wasmtime#14549](https://github.com/bytecodealliance/wasmtime/pull/14549) | short maintainer request | PASS 2.12M | PASS 2.91M | PASS 1.69M |
| [`nushell_record_commands`](../cases/dev/oneshot/rust/nushell_record_commands/case.yaml) | Rust | [nushell/nushell#19190](https://github.com/nushell/nushell/pull/19190) | acceptance spec | FAIL 3.40M | PASS 2.03M | PASS 2.33M |
| [`nushell_finally_unwind`](../cases/dev/oneshot/rust/nushell_finally_unwind/case.yaml) | Rust | [nushell/nushell#19052](https://github.com/nushell/nushell/pull/19052) | short maintainer request | PASS 2.59M; PASS 2.63M | PASS 2.22M | PASS 2.50M |
| [`cargo_locked_prerelease`](../cases/dev/oneshot/rust/cargo_locked_prerelease/case.yaml) | Rust | [rust-lang/cargo#17464](https://github.com/rust-lang/cargo/pull/17464) | issue report | FAIL 1.35M | FAIL 1.24M | FAIL 1.06M |
| [`duckdb`](../cases/dev/longrun/cpp/duckdb/sequence.yaml), 15 turns | C++ | duckdb/duckdb #24258, #24228, #24526, #24683, #24700, #24015, #24600, #24760, #24788, #24784, #24669, #24786, #24660, #24901, #24846 | mixed issue reports and requests | not calibrated | not calibrated | 14/14 turns PASS 25.2M |
| [`eslint`](../cases/dev/longrun/js/eslint/sequence.yaml), 15 turns | JavaScript | eslint/eslint #21047, #21050, #21051, #21057, #21058, #21069, #21094, #21096, #21081, #21167, #21166, #21163, #21173, #21175, #21207 | mixed issue reports and requests | not calibrated | not calibrated | 14/14 turns PASS 7.6M |

The Octomind `duckdb_sql_export_sources` calibration sample hit the former
45-minute case limit; every one-shot now has a 90-minute limit.

In the final check every Codex one-shot failure was traced to a requirement the
instruction states (Cargo C4; Polars P1, P2, P4 and P6; DuckDB Parquet D6; Vue
select S2; Vue transition hydration with `appear`), so no instruction was
changed. `duckdb_sql_export_sources` passed under its repaired instruction, and
both sequences ran end to end with their unscored turns and the repaired ESLint
turn 12. The tool audit found no forbidden tool use.

Void observations are excluded above: Octomind failures at 2.28M for
`nushell_finally_unwind`, 0.71M for `aiohttp_paused_content_eof`, and 2.05M for
`cargo_locked_prerelease`; the Codex `cargo_locked_prerelease` infrastructure
failure; and the Octomind 2.40M `pydantic_deque_schema` run whose tokens were
valid but whose verdict was invalidated by a deselection-path harness bug. All
pre-repair `guzzle_cookie_prefixes` samples are also void.

## Unscored sequence turns

An unscored turn is not sent to the client and contributes no solve, token, or
time result. Its gold source change is applied so later turns still begin from
the intended cumulative repository state.

- DuckDB turn 6 is unscored because no admissible upstream test asserts the
  row-group pruning behavior at the core of the task; the selected generic
  tests pass without the simplification.
- Streamdown turn 2 is unscored because no upstream test checks what the new
  `streamdown/core` entry imports; an entry that still loads `rehype-raw` passes.
- Turn 7 of the removed October ESLint sequence is unscored because its upstream tests cover the
  override/implements exemptions, not computed literal keys under name-based
  ignores; a fix missing the requested core behavior can pass them.

The frozen manifest is [configs/suites/gold.txt](../configs/suites/gold.txt).
Run and publication mechanics remain governed by
[the GOLD protocol](gold/PROTOCOL.md) and [HARNESS.md](HARNESS.md).
