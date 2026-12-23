# Showcase

One everyday request goes to several models in octomind. We keep what each of them made,
three judges tick a checklist, and octomind-web shows the results side by side. A result
is never a pass or a fail. It has boxes ticked, for example 7 of 9.

This is separate from the creator benchmark (`docs/CREATOR_BASELINE.md`), which scores
from 0 to 100 and turns a failed check into 0.

## Cases

One file per case in `configs/showcase/`. Each file starts with why the case is there:
a source for how many people ask this, or a note that it is our own choice.

| Case | Agent | Result |
| --- | --- | --- |
| `browser-game` | developer | page |
| `fix-my-page` | developer | page |
| `trip-money` | developer | page |
| `event-website` | designer | page |
| `sales-report` | analyst | page |
| `seasons-lesson` | tutor | page |
| `promo-video` | producer | video |
| `sky-reel` | producer | video |
| `influencer-campaign` | marketer | document |
| `rent-or-buy` | financial-planner | document |
| `family-trip` | travel-agent | document |
| `job-application` | coach | document |
| `battery-article` | writer | document |
| `laid-off-post` | writer | document |
| `unpaid-invoice` | writer | document |
| `birthday-sketch` | writer | document |
| `comment-replies` | community-manager | document |
| `family-dinners` | chef | document |
| `which-laptop` | shopper | document |
| `business-idea` | founder | document |
| `doctor-symptoms` | doctor | chat |
| `deposit-dispute` | lawyer | chat |
| `quit-my-job` | mentor | chat |
| `after-the-fight` | mentor | chat |
| `silent-teenager` | family-advisor | chat |
| `dog-ate-chocolate` | vet | chat |
| `dripping-tap` | handyman | chat |
| `homework-percent` | tutor | chat |

People in the cases are fictional.

### Case file

| Key | Meaning |
| --- | --- |
| `agent` | Agent of octomind-tap that gets the request, with its own prompt and tools |
| `kind` | `page`, `video`, `document` or `chat` |
| `file` | File the request asks for. A chat has none |
| `timeout_minutes` | Time for all messages together. What was saved by then still counts |
| `title`, `summary` | Website text, in `en` and `ru` |
| `ask` | The person's messages. Only a chat has more than one |
| `inputs` | Files put next to the agent: name and text |
| `boxes` | What a person would check, as statements that are true of a good result |
| `judge_notes` | Answer key for the judges |
| `play` | For a page: what the browser does while it is recorded |

The agent gets `ask` and `inputs`. Boxes and the answer key never enter its container.

Rules for a new case:

- Write the request the way a person would type it. Everything a box checks must follow
  from the request or from common sense.
- Use 8 or 9 boxes. Each is one plain statement a judge can see in the result.
- A box that any competent answer gets tells nobody anything. Ask whether the thing works,
  not whether it is there: "every sum is right" instead of "there is a budget".
- Every case needs at least one box about being correct, with the facts in `judge_notes`.
- Put facts that need checking into `judge_notes`, with the source at the top of the file.
- Changing `ask`, `inputs`, `agent`, `file` or the time limit makes old runs unusable.
  Changing a box or the notes only needs judging again.

`play` steps: `wait` (ms), `press` (key), `hold` (key, with `ms`), `scroll` (0 to 1),
`slide` (drags the first slider to 0 to 1 of its width), `shot` (name of the picture).

## Setup

On the benchmark host, once:

```bash
docker build -f docker/Dockerfile.agent -t octobench-agent:latest docker
docker build -f docker/Dockerfile.showcase -t octobench-showcase:latest docker
git clone --depth 1 --branch feature/flat-agents https://github.com/muvon/octomind-tap ~/.cache/octobench/showcase-tap
```

The branch is the `ref` of `[registry]` in `configs/octomind/octomind.toml`. The showcase has
its own copy of the tap because `~/.cache/octobench/tap` belongs to GOLD: updating it, or
running `scripts/prepare_caches.sh` with this image, would change a GOLD round in progress.
Do not build the images while a timed round is running on the same host.

Before every command below:

```bash
export OCTOMIND_TAP_CACHE=~/.cache/octobench/showcase-tap
```

Keys: the provider key of each model (or the ChatGPT login), `DEEPSEEK_API_KEY` for web search,
`ISOQUANT_API_KEY` and `TYPESAFE_API_KEY` for octomind's compression and supervisor, and
`OPENROUTER_API_KEY` for the judges. This tells what is missing and calls no model:

```bash
python3 -m cli.showcase check --models gpt-6.3-astra,glm-5.4
```

## Smoke

Every case once with one model, then the judges. **Both commands cost money.**

```bash
python3 -m cli.showcase run   --models glm-5.4 --runs 1 --out results-showcase-smoke
python3 -m cli.showcase judge --models glm-5.4 --out results-showcase-smoke
python3 -m cli.showcase report --runs 1 --out results-showcase-smoke
```

Add `--cases browser-game,doctor-symptoms` to run only some. Open `report.html` in the
output folder and read the boxes against the results: a box that judges read differently
from you is a fault of the case, so fix it before the full round.

## Full round

```bash
python3 -m cli.showcase run   --models gpt-6.3-astra,glm-5.4
python3 -m cli.showcase judge
python3 -m cli.showcase report
```

- To cover more models first, run each at its default effort only and add `@all` later.
- Any key of `configs/models.yaml` with an `octomind` entry works as a model, once its
  reasoning efforts are listed in `configs/showcase.yaml`.
- `glm-5.4` runs the model's default effort, `glm-5.4@high` one effort and `glm-5.4@all`
  every effort it has. Each effort is a result of its own, and the website compares the
  efforts of one model. Side by side it shows all models at one effort, which the visitor
  can change. A model without that effort is shown at its next lower one, and the page
  says so.
- The same command continues where it stopped. Finished runs are kept, failures on our
  side are repeated, and the earlier attempt stays beside it as `r1.old-<time>`.
- An agent that saves nothing is an empty result with 0 boxes. It stays in the numbers.
- `capture` takes the pictures again where only they failed.
- To add a model later, run it into the same folder and export again.

## Judges

`configs/showcase.yaml` names three OpenRouter models from three makers. `@low` after a name
sets how long that judge thinks. Each votes alone: it names the worst mistake it found, then
gives a reason and a yes or no for every box. The answer format is enforced, so no box is
skipped. A box is ticked when two say yes. Judges do not see the model's name. A model whose maker is on the panel is refused, so testing Gemini means
replacing the Gemini judge and judging everything again with `judge --force`.

A page is shown to them as pictures from a computer and a phone, its text, its source and
measured facts such as errors. A video is shown as about one frame a second, 24 at most, so
judges cannot rate motion between frames or sound.

### Cost of judging

Measured on 2026-12-23 on five results with known mistakes. Most of it is the judges' own
thinking.

| Judge | Per result | Known mistake found |
| --- | --- | --- |
| `google/gemini-4-hydrogen` (in use) | $0.052 | 4 of 5 |
| `x-ai/grok-4.7@low` (in use) | $0.037 | 5 of 5 |
| `mistralai/mistral-large-4-0` (in use) | $0.017 | 4 of 5 |
| `google/gemini-4-hydrogen@low` | $0.026 | 4 of 5 |
| `anthropic/claude-haiku-5.5` | $0.002 | 4 of 5, with 4 more "no" votes |

The panel in use costs about $0.105 per result, so 28 cases of one model at one effort cost
about $3. Changing any judge, or only its effort, makes every verdict outdated: `judge` then
pays for all of them again. Run `judge` with `--models` to keep it to the results you mean.

## Number of runs

Now: one run of each case per model and effort (`runs: 1` in `configs/showcase.yaml`). One
run is an example of what a model does, not a ranking, and the website says so.

Later: five runs. Set `runs: 5`, run the same command again, and only the missing runs are
made. The shown run is then the one with the most ticked boxes, then the most single yes
votes. The website switches by itself to showing the best and the median, because the best of
five flatters a model that is often worse.

## Publishing

```bash
python3 -m cli.showcase export --web ../octomind-web   # add --pick browser-game/glm-5.4@medium=3 to choose
python3 -m cli.showcase upload --dry-run
python3 -m cli.showcase upload
```

`export` refuses models with missing runs or verdicts. With `--unscored` it also takes results
that no judge has seen: the website shows them as "not scored yet", after the scored ones.
Judge them later and export again to fill the scores in. It writes one JSON per case into
`src/lib/data/showcase/` of octomind-web and the public files into `bundle/`. The website
shows a case as soon as its JSON is there.

`export` never removes a model or a score the website already shows, so name every published
model and effort in `--models`, not only the new ones.

`upload` sends `bundle/` to R2, only the files that are not there yet. It reads the account id,
the key id and the secret from `OCTOMIND_SHOWCASE_ACCOUNT_ID`, `OCTOMIND_SHOWCASE_KEY_ID` and
`OCTOMIND_SHOWCASE_ACCESS_KEY`. **Uploaded files are public.** Upload before the website is
deployed, or its pictures are missing.

To add results later: `run`, `judge` (or leave them unscored), `export`, `upload`, then deploy
octomind-web. The website needs no code change. English search titles of the case pages are in
`src/lib/data/showcase/seo.ts` there, their keywords in its `keywords.md`. Doctor, dog and
teenager pages are kept out of search engines on purpose.

Runs from another machine: copy the results folder over first, for example
`rsync -a dev:work/muvon/octobench/results-showcase/ results-showcase/`.

The bucket and its address (`bucket` and `origin` in `configs/showcase.yaml`) must be
created in Cloudflare once: a public R2 bucket with a custom domain. Now they are
`octomind-showcase` and `https://showcase.octomind.cloud`. The address must stay outside
`octomind.run`, and so must not be its CDN: the pages are written by models, and a script
under `octomind.run` could set cookies for the whole site.

### Safety

- The agent's container gets the key of its own model, search, compression and supervisor.
  The judges' key, the keys of other models and other logins stay outside.
- Deliverables are opened in a container without network and without keys.
- A result that contains the value of a provider key is held back as `leaked`. `export`
  also refuses text shaped like a key.
- The website shows pages in a frame from another domain, which cannot reach the site
  around it.

## Versions

Every run keeps the octomind version and the commit of octomind-tap its agent came from. Both
are in the report, in the exported JSON and on the website. `run` refuses a tap copy with
local changes, because such a result belongs to no commit. To move to newer agents, update
the copy with `git -C ~/.cache/octobench/showcase-tap pull` and start a new results folder:
runs from two tap commits should not be mixed in one comparison.

A run differs from octomind's defaults in three limits, for every model: no maximum length of
an answer beyond the provider's own, no total time for one answer, and ten minutes of silence
before an answer counts as stuck. A long page needs all three.

Three providers get a fixed limit of 131,072 tokens instead of none (`EXPLICIT_LIMIT_PROVIDERS`
in `benchmarks/showcase.py`). Without it Isoquant stops at 16,384 and cuts a page in half, and
Alibaba refuses the request. Check this for every new provider: the sign is `Invalid streamed
tool input JSON`.

## Running it safely

- Two runs at a time on the shared host. Run from a frozen copy of the repository, so that
  edits do not change a round in progress.
- GPT models use the same ChatGPT login as GOLD. Run them only when GOLD is finished, not
  while it is paused in the middle of a round.
- High efforts are slow: `glm-5.4` took about 1 hour for 28 cases at low, 3 at high and 8 at
  medium, two at a time.
- Repeat only failures on our side (`infra_error`): a stream that stopped, a usage limit. After
  a usage limit wait before the next attempt.
- Results are not in git. Back up the results folder: the website keeps only the shown text
  and the bucket only the public files.

## Known limits

- The cost of a run is octomind's own session total. It includes the agents the session
  starts, compression and the supervisor. It is unknown when octomind has no price for the
  model or the run was cut off. Paid search and tools are not in it.
- Tokens cover the same work as the cost, with compression and the supervisor. They are read
  from the logs of a run at export, so older runs have them too. Some providers do not
  report thinking on its own, so 0 can also mean "not reported".
- Agents use the live web, so two runs can see different pages.
