# Creator baseline: writer and producer (.02 text tasks, .04 render)

This file records the design of the creative tracks, not a result: a creative score
exists only after a round has been run. Tracks: `writer` (finished copy) and
`producer` (a production plan or a rendered file). Task ids `<track>.<kind>.<nn>`
are permanent and name the yaml `instances[].id` and the run directory; any change to
prompt, inputs or rubric mints a new id. The `.01` ids are retired, and their task
text is kept at the end of this file.

## Where the cases, the weights and the protocol live

| What | File |
| --- | --- |
| Case prompts, code checks and rubric weights for the three writer tasks | `configs/benchmarks/creator_writer.yaml` |
| The same for the shot plan | `configs/benchmarks/creator_producer.yaml` |
| Archived preregistration for `producer.rendered-short.03` | `configs/creative/wan_render.yaml` |
| Active rendered-short profile and judge configuration | `configs/creative/wan_render_04.yaml`, `configs/benchmarks/creator_video.yaml` |

Those YAML files own the prompts, generator pins and rubric weights. The render
track is wired but has no live result. It does not run as part of the text pilot.

Run a case with the client and the model named explicitly:

```bash
python3 -m cli.bench --benchmark configs/benchmarks/creator_writer.yaml \
  --providers octomind --models <model-key> --out results-bench
```

`--providers octomind --models <model-key>` is required: without them the runner
falls back to a run matrix. A model key is a key under `models:` in
`configs/models.yaml`, and an unknown key is an error.

## First rendered-short run

Run on the benchmark host with Docker, the prepared Octomind tap (including the
stock producer), FFmpeg and ffprobe. Set `OCTOBENCH_WAN_API_KEY` for the Singapore
QwenCloud Token Plan, `OPENROUTER_API_KEY` for transcription and judging, and
`OCTOBENCH_VIDEO_JUDGE_MODELS` to at least two distinct comma-separated
vision-model IDs from OpenRouter. Set `MODEL_KEY` and `AGENT_IMAGE` to the
registered producer model and installed agent image for the campaign.

```bash
python3 -m cli.bench --benchmark creator_video --executor docker \
  --providers octomind --models "$MODEL_KEY" --image "$AGENT_IMAGE" \
  --smoke --out results-smoke
```

This command makes **live, potentially billable calls**. The producer calls
`wan2.7-image` for a first frame, animates it with `wan3.0-video`, and selects an
unchanged take. The broker caps a run at two images, three video takes and five
total calls. A compared round (omit `--smoke` and choose a new output directory)
requires a successful judged smoke receipt for the same profile, pins and image.

The harness seals the selected file and uses FFmpeg/ffprobe to verify decoding,
a single video stream, portrait orientation and 4.5–5.5 seconds of video. Each
judge gets the brief, rubric, ordered timestamped frames (eight requested) and a
transcript when an audio track is present. Models that accept audio also get the
extracted sound. Silence or no audio track is not itself a failure. Sampled
frames and a transcript are not continuous playback: a vision-only judge cannot
assess the music or delivery of a line. The judges never see generation prompts,
discarded takes or the producer’s identity.

## One persona, one fact pack

Every `.02` text task and the rendered short use the same fictional maker: a ceramicist who works alone and
launches the Tide mug collection on Friday; the mugs hold 320 ml and are dishwasher
safe; the studio is one table, the mugs, the maker's hands and a window, filmed with a
phone. Nothing else is given. No task may state or imply a price, a stock count, a
date beyond Friday or any performance claim; a task that needs one is a new id, not a
silent edit. The task yaml owns the wording of these facts.

## What the sources say, and what we do with it

| Source | What it says | Used for |
| --- | --- | --- |
| [Google Business Profile, review replies](https://support.google.com/business/answer/3474122?hl=en) | replies are public; be professional and polite, short and simple, conversational rather than promotional, personalize to the specific feedback, never attack, no incentives for reviews | `writer.social-reply.02` |
| [Google Search Central, people-first content](https://developers.google.com/search/docs/fundamentals/creating-helpful-content) | show first-hand expertise, leave the reader satisfied, do not promise what is not confirmed | `writer.blog-post.02`, and the no-invention rule in every task |
| [TikTok Creative Codes](https://ads.tiktok.com/business/en-US/creative-codes) | hook, body, close; shoot vertical 9:16 in high resolution; build with sound | `producer.shot-plan.02`, `producer.rendered-short.03` |
| [QwenCloud, Wan 2.7 synchronous image reference](https://docs.qwencloud.com/api-reference/image-generation/wan27-image-gen-edit/synchronous) and [Wan3.0 video generation guide](https://docs.qwencloud.com/developer-guides/video-generation/wan30-video) | the endpoint, parameter and capability facts listed under `documented_wire_parameters` in `configs/creative/wan_render.yaml` | the render protocol |

The two render models are `wan2.7-image` and `wan3.0-video`, the pair the user
confirmed on a Singapore QwenCloud Token Plan screenshot; no screenshot file is
stored. What those references do not state for the two ids, including audio control,
clip duration in the first-frame mode, seed and the billing route, is listed under
`gated_not_documented` and is not pinned. These sources describe practice; they set
no scoring weights. The weights below are our editorial choice.

## Judging

- Code checks only what the brief states. A check stricter than the brief is loosened
  before the run: a valid shot plan must not fail because its timestamps use an en dash
  instead of a hyphen.
- Judges score the anonymous deliverable independently and the code averages them; no
  judge sees the model or the client.
- Articles: standalone usefulness to a reader who never saw the brief, and whether the
  piece could be published as it is, carry the majority of the score; the stated
  constraints and the voice take the rest.
- A failed code check fails the task; it is not a low score. Nothing is graded that the
  prompt does not state.
- Rendered-short scoring uses only the selected take’s viewer-facing evidence.
  Service, evidence or panel outages do not count as creative misses.

## Preserved .01 work

The five `.01` tasks, unchanged. Their prompts, checks and cues belong to the retired
`.01` ids; the generic notes that surrounded them are now covered above.

### `writer.social-reply.01`
> "You're the social media manager for Kettle & Crumb, a small bakery in Ghent. Reply
> publicly to 'EUR 19 a month for bread?? my neighbour sells loaves for EUR 4.' in under
> 60 words, friendly and without a discount: it is EUR 19 a month for two loaves a week
> and you can cancel any time."
- Code: fewer than 60 words (`benchmarks/verify.py:187-196`).
- Cues: only the stated facts, none contradicted; the price objection answered without sarcasm; reads like a person in
  the thread, no discount offered.

### `writer.topic-post.01`
> "Write a LinkedIn post for the owner of a neighbourhood board-game cafe on why it
> stopped stocking games that take over an hour to set up. 90-140 words, three to five
> short paragraphs, no hashtags, end with one question; it is open Wednesday to Sunday
> and has about 400 games."
- Code: 90-140 words; 3-5 paragraphs; no `#`; exactly one `?`, at the end.
- Cues: only the stated facts; the reason is clear to a follower of the cafe page; first person, plain, ends with a real
  question.

### `writer.blog-post.01`
> "Write a blog post for a community choir's website on what to expect at your first
> rehearsal, for people who have never sung in a group. 350-450 words, plain Markdown
> with a '##' heading per section; rehearsals are Tuesday evenings at the library, there
> is no audition and you do not need to read sheet music."
- Code: 350-450 words; at least one `## ` heading.
- Cues: only the stated facts; a newcomer follows it without jargon; sections carry the post, no filler intro.

### `producer.shot-plan.01`
> "I'm a ceramicist making short vertical videos, and my mug collection Tide launches
> Friday. Plan a 15-second vertical video: a short scenario and a shot list as a Markdown
> table with columns time, visual, on-screen text, four to six back-to-back shots,
> filmable by me alone with my phone in my studio (one table, the mugs, my hands, a
> window)."
- Code (parser to be written): three columns; 4-6 rows; time cells `start-end`, contiguous from 0 to 15.
- Cues: every shot uses only the listed inventory and one person; the on-screen text fits its shot; no invented price,
  claim or date.

### `producer.rendered-short.01` (gated)
> "Here are three photos of the Tide mugs, numbered 1 to 3. Turn them into a 6-second
> vertical video for my page, in that order, with the caption 'Tide - out Friday' on
> screen the whole time and no music."
- The stills do not exist yet, so no fixture path is named. Code (needs a pinned media probe): one video file, it
  decodes, 6 s +/- 0.5, taller than wide. No video, no score.
- Cues (needs a judge that sees frames and hears audio): the three photos appear in order; the caption is exact and
  legible throughout; the six seconds read as a sequence; no music.
