# Đảo Học Tập — Learning Island

> Ứng dụng học Toán lớp 2 trên iPad: con trả lời câu hỏi để kiếm khối, rồi dùng khối xây hòn đảo bay của mình.
> Chạy hoàn toàn trên máy, không cần mạng sau lần mở đầu, không có tài khoản hay máy chủ.

An offline iPad web app that teaches grade-2 Vietnamese maths (Toán 2, Kết nối tri thức). A child answers short
questions to earn blocks, then builds on a floating isometric island. Each lesson has three levels, and the app
steps back to an easier level, with a picture hint, when he struggles. Progress stays on the iPad.

## Features

- **Lessons:** topics 1–3 (18 lessons), each with 3 levels of generated, original questions (about 50 per level).
  Rounds of 5 questions, worked steps after a wrong answer, a step-back with a picture hint after two wrong in a row,
  warm-ups from mastered lessons, and Vietnamese read-aloud.
- **Island:** tap to place a block, long-press to remove, undo. The land grows and new block types unlock as topics
  are mastered.
- **Rewards:** blocks, stars, a badge per lesson and topic, a creature friend per skill, and Mây (the cloud mascot),
  who grows with each topic.
- **Big Challenge:** once topics 1–3 are mastered, mid-term practice papers scored out of 10, with no time limit.
- **Parent area ("Bố mẹ"):** a PIN, a daily time limit with a gentle goodbye, each lesson's progress and mistakes
  with worked steps, reporting a bad question, minutes played over 14 days, bonus blocks, and backup/restore to a file.
- **Offline:** installable to the home screen from Safari; after the first visit everything works without a network.

## Repository layout

| Path | What it holds |
|---|---|
| `app/` | The web app: Vite, React 19, TypeScript, three.js (react-three-fiber), zustand, IndexedDB, vite-plugin-pwa |
| `app/src/engine/` | Pure game rules: mastery levels, rewards, unlocking, question picker, daily limit, `tuning.ts` |
| `app/e2e/` | Playwright tests (WebKit at iPad size, 820×1180) |
| `tools/` | Python content pipeline: question generators, SVG figures, content package builder, validators |
| `data/` | Generated topic maps, question banks, mid-term papers and road maps (see [`data/README.md`](data/README.md)) |
| `tests/` | pytest suite for the content pipeline |
| `docs/` | Deploy guide, playtest checklist, design spec and build plan |

The textbook PDFs used as references stay local in `assets/` and are never committed. All questions are original.

## Quick start

Requirements: Node.js 22+ and Python 3 (tested with Node 22.23 and Python 3.14; the pipeline uses only the standard library, plus `pytest` for tests).

```bash
cd app
npm install
npm run content      # generate the question package into app/public/content (git-ignored)
npm run dev          # open the printed address; use an iPad-sized window
```

## Tests

```bash
python -m pytest tests -q                    # content generators and package
cd app
npx vitest run                               # game rules and stores
npx tsc -b                                   # types
npx playwright install webkit                # first time only
npx playwright test                          # end-to-end, incl. offline launch (builds a preview server)
```

## Build and deploy

```bash
cd app
npm run content
npm run build                                # output in app/dist/
BASE_PATH=/dao-hoc-tap/ npm run build        # when hosted in a sub-folder, e.g. GitHub Pages
```

`app/dist/` is a static site: any HTTPS host works (GitHub Pages, Cloudflare Pages, Netlify). Installing on the
iPad, setting up the parent PIN and keeping backups: [`docs/deploy.md`](docs/deploy.md).

## Tuning and content

- Every gameplay number (pass rule, round size, blocks per answer, time warning…) is in
  [`app/src/engine/tuning.ts`](app/src/engine/tuning.ts); [`docs/playtest.md`](docs/playtest.md) says which one to
  change for what you observe.
- Questions come from generators in `tools/generators/`. To change a lesson, edit its generator, bump its version,
  and rebuild with `npm run content`. Review sample pages with `python tools/review_samples.py`.

## Project documents

- [`spec.md`](spec.md): system architecture and the rules as built
- [`feature_list.md`](feature_list.md): every feature and its status
- [`session_handoff.md`](session_handoff.md): what is done, what remains, decisions
- [`docs/superpowers/specs/`](docs/superpowers/specs/) and [`docs/superpowers/plans/`](docs/superpowers/plans/):
  the approved design, the build plan, and the record of decisions made during the build
