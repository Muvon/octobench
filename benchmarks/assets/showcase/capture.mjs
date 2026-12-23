// Opens one deliverable in headless Chromium and records what a visitor would see.
// Runs inside the showcase image with no network (benchmarks/showcase.py: capture).
//   /job.json  { kind, file, play }    /in  the deliverable    /out  pictures and capture.json
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs';

const MODULES = `${process.env.OCTOMIND_PLAYWRIGHT_DIR}/node_modules`;
const { chromium } = createRequire(import.meta.url)(`${MODULES}/playwright`);

const DESKTOP = { width: 1440, height: 900 };
const PHONE = { width: 390, height: 844 };
const RECORDING = { width: 1280, height: 720 };
const STEP_TIMEOUT_MS = 15_000;
const SETTLE_MS = 1_500;
// About one frame a second, so a judge can tell how long a line of text stays.
const MIN_FRAMES = 8;
const MAX_FRAMES = 24;
const MAX_TEXT = 40_000;
const MAX_LISTED_ERRORS = 10;

const job = JSON.parse(readFileSync('/job.json', 'utf8'));
const source = `/in/${job.file}`;
const facts = { kind: job.kind, shots: [] };

const jpeg = (page, name, options = {}) =>
	page.screenshot({ path: `/out/${name}.jpg`, type: 'jpeg', quality: 82, timeout: STEP_TIMEOUT_MS, ...options });

// A page that never answers must not hold the capture: page.evaluate has no timeout of its own.
const within = (promise) =>
	Promise.race([
		promise,
		new Promise((_, reject) => setTimeout(() => reject(new Error('the page stopped responding')), STEP_TIMEOUT_MS))
	]);

async function openPage(browser, options, problems) {
	const context = await browser.newContext(options);
	const page = await context.newPage();
	page.on('dialog', (dialog) => dialog.dismiss().catch(() => {}));
	page.on('pageerror', (error) => problems.errors.push(String(error.message ?? error).slice(0, 300)));
	page.on('console', (message) => {
		if (message.type() === 'error') problems.errors.push(message.text().slice(0, 300));
	});
	page.on('request', (request) => {
		if (/^(https?|wss?):/.test(request.url())) problems.external.add(request.url().slice(0, 200));
	});
	await page.goto(`file://${source}`, { waitUntil: 'load', timeout: STEP_TIMEOUT_MS });
	await page.waitForTimeout(SETTLE_MS);
	return { context, page };
}

const overflows = (page) =>
	within(page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1));

const scrollTo = (page, share) =>
	within(
		page.evaluate((part) => {
			const room = document.documentElement.scrollHeight - window.innerHeight;
			window.scrollTo({ top: room * part, behavior: 'smooth' });
		}, share)
	);

// Drags the first slider to a share of its width. A lesson without a slider is dragged
// across its largest drawing instead, which is where a visitor would try.
async function slide(page, share) {
	const slider = page.locator('input[type=range]:visible').first();
	if (await slider.count()) {
		await slider.scrollIntoViewIfNeeded({ timeout: STEP_TIMEOUT_MS });
		const box = await slider.boundingBox();
		const y = box.y + box.height / 2;
		const at = await within(
			slider.evaluate((el) => (el.value - (el.min || 0)) / ((el.max || 100) - (el.min || 0)))
		);
		await page.mouse.move(box.x + box.width * at, y);
		await page.mouse.down();
		await page.mouse.move(box.x + box.width * share, y, { steps: 20 });
		await page.mouse.up();
		return 'dragged the slider';
	}
	let largestDrawing = null;
	let largestSize = 0;
	for (const drawing of await page.locator('canvas:visible, svg:visible').all()) {
		const box = await drawing.boundingBox();
		const size = box ? box.width * box.height : 0;
		if (size > largestSize) [largestDrawing, largestSize] = [drawing, size];
	}
	if (!largestDrawing) return 'found nothing to drag';
	await largestDrawing.scrollIntoViewIfNeeded({ timeout: STEP_TIMEOUT_MS });
	const largest = await largestDrawing.boundingBox();
	const y = largest.y + largest.height / 2;
	await page.mouse.move(largest.x + largest.width / 2, y);
	await page.mouse.down();
	await page.mouse.move(largest.x + largest.width * share, y, { steps: 20 });
	await page.mouse.up();
	return 'dragged across the largest drawing';
}

async function play(page) {
	const log = [];
	for (const step of job.play) {
		const [action] = Object.keys(step).filter((key) => key !== 'ms');
		const value = step[action];
		try {
			let note = '';
			if (action === 'wait') await page.waitForTimeout(value);
			else if (action === 'press') await within(page.keyboard.press(value));
			else if (action === 'hold') {
				await within(page.keyboard.down(value));
				await page.waitForTimeout(step.ms);
				await within(page.keyboard.up(value));
			} else if (action === 'scroll') await scrollTo(page, value);
			else if (action === 'slide') note = await slide(page, value);
			else if (action === 'shot') {
				await jpeg(page, `play-${value}`);
				facts.shots.push({ file: `play-${value}.jpg`, label: `Computer, ${value.replaceAll('-', ' ')}` });
			}
			log.push(`${action} ${value}${note ? `: ${note}` : ''}`);
		} catch (error) {
			log.push(`${action} ${value}: failed, ${error.message.split('\n')[0]}`);
		}
	}
	return log;
}

const ffmpeg = (...args) => execFileSync('ffmpeg', ['-v', 'error', '-y', ...args], { stdio: ['ignore', 'pipe', 'inherit'] });
const H264 = ['-c:v', 'libx264', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'];

async function capturePage(browser) {
	const problems = { errors: [], external: new Set() };
	facts.text = '';

	// A page that hangs or breaks is what the model delivered: the visit ends there, the
	// judges are told, and the other visits still happen.
	async function visit(label, options, look) {
		try {
			const { context, page } = await openPage(browser, options, problems);
			try {
				await look(page);
			} finally {
				await context.close();
			}
		} catch (error) {
			problems.errors.push(`${label}: ${error.message.split('\n')[0]}`);
		}
	}

	await visit('on a computer', { viewport: DESKTOP }, async (page) => {
		await jpeg(page, 'desktop');
		facts.card = 'desktop.jpg';
		facts.shots.push({ file: 'desktop.jpg', label: 'Computer, right after opening' });
		facts.text = (await within(page.evaluate(() => document.body.innerText))).slice(0, MAX_TEXT);
		facts.sideways_scroll_on_computer = await overflows(page);
	});

	const phone = { viewport: PHONE, isMobile: true, hasTouch: true, deviceScaleFactor: 2 };
	await visit('on a phone', phone, async (page) => {
		await jpeg(page, 'mobile');
		facts.shots.push({ file: 'mobile.jpg', label: 'Phone, right after opening' });
		facts.sideways_scroll_on_phone = await overflows(page);
		await scrollTo(page, 0.5);
		await page.waitForTimeout(SETTLE_MS);
		await jpeg(page, 'mobile-middle');
		facts.shots.push({ file: 'mobile-middle.jpg', label: 'Phone, scrolled to the middle' });
		await scrollTo(page, 0);
		await page.waitForTimeout(SETTLE_MS);
		await page.touchscreen.tap(PHONE.width / 2, PHONE.height / 2);
		await page.waitForTimeout(SETTLE_MS);
		await jpeg(page, 'mobile-tapped');
		facts.shots.push({ file: 'mobile-tapped.jpg', label: 'Phone, after one tap in the middle' });
	});

	mkdirSync('/tmp/recording');
	const recorded = { viewport: RECORDING, recordVideo: { dir: '/tmp/recording', size: RECORDING } };
	await visit('while it was used', recorded, async (page) => {
		facts.steps = await play(page);
	});
	const [recording] = readdirSync('/tmp/recording');
	if (recording) {
		ffmpeg('-i', `/tmp/recording/${recording}`, ...H264, '-crf', '28', '/out/play.mp4');
	}

	facts.errors = [...new Set(problems.errors)].slice(0, MAX_LISTED_ERRORS);
	facts.external_requests = [...problems.external].slice(0, MAX_LISTED_ERRORS);
}

// Null when no player could open the file. That is what the model delivered, so the judges
// are told. Any later failure is ours and ends the capture, which can be repeated.
function probeVideo() {
	try {
		const probe = JSON.parse(
			execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-show_format', '-of', 'json', source])
		);
		const video = probe.streams.find((stream) => stream.codec_type === 'video');
		return video && Number(probe.format.duration) > 0 ? { probe, video } : null;
	} catch (error) {
		if (error.status === 1) return null;
		throw error;
	}
}

function captureVideo() {
	const opened = probeVideo();
	if (!opened) {
		facts.unplayable = true;
		return;
	}
	const { probe, video } = opened;
	const duration = Number(probe.format.duration);
	const frames = Math.min(MAX_FRAMES, Math.max(MIN_FRAMES, Math.round(duration)));
	facts.width = video.width;
	facts.height = video.height;
	facts.seconds = Math.round(duration * 10) / 10;
	facts.has_sound = probe.streams.some((stream) => stream.codec_type === 'audio');
	for (let index = 0; index < frames; index += 1) {
		// Middle of each equal slice: the very first and last instants are often blank.
		const at = (duration * (index + 0.5)) / frames;
		const file = `frame-${String(index + 1).padStart(2, '0')}.jpg`;
		ffmpeg('-ss', at.toFixed(3), '-i', source, '-frames:v', '1', '-vf', 'scale=-2:960', '-q:v', '4', `/out/${file}`);
		facts.shots.push({ file, label: `${at.toFixed(1)} s` });
	}
	// H.264 needs even sides.
	ffmpeg('-i', source, '-vf', 'scale=trunc(iw/2)*2:trunc(ih/2)*2', ...H264, '-crf', '23', '-c:a', 'aac', '/out/video.mp4');
	facts.card = `frame-${String(Math.ceil(frames / 2)).padStart(2, '0')}.jpg`;
}

const PAPER = `body{font:17px/1.55 system-ui,'Noto Sans',sans-serif;color:#16161d;background:#fff;margin:0;padding:48px 64px}
h1{font-size:34px;line-height:1.15}h2{font-size:24px}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:6px 10px;text-align:left}
.user{background:#ede7fb;margin:0 0 20px 20%;padding:14px 18px}.agent{border-left:4px solid #a855f7;margin:0 10% 24px 0;padding:0 18px}`;

async function captureText(browser) {
	const { marked } = await import(`${MODULES}/marked/lib/marked.esm.js`);
	const raw = readFileSync(source, 'utf8');
	const body =
		job.kind === 'document'
			? marked.parse(raw)
			: JSON.parse(raw)
					.chat.map((message) => `<div class="${message.from}">${marked.parse(message.text)}</div>`)
					.join('');
	const context = await browser.newContext({ viewport: { width: 1200, height: 800 }, javaScriptEnabled: false });
	const page = await context.newPage();
	await page.setContent(`<meta charset="utf-8"><style>${PAPER}</style>${body}`, { timeout: STEP_TIMEOUT_MS });
	await jpeg(page, 'card');
	await context.close();
	facts.card = 'card.jpg';
}

if (job.kind === 'video') {
	captureVideo();
} else {
	const browser = await chromium.launch({ args: ['--no-sandbox'] });
	try {
		await (job.kind === 'page' ? capturePage(browser) : captureText(browser));
	} finally {
		await browser.close();
	}
}
writeFileSync('/out/capture.json.part', JSON.stringify(facts, null, 2));
renameSync('/out/capture.json.part', '/out/capture.json');
