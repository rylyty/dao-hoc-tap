# Putting Đảo Học Tập on his iPad

The app is a static website: no server code and no database. Progress is stored on the iPad itself
(IndexedDB), so the only thing to host is a folder of files. After the first visit it works with no network.

## 1. Build

```bash
cd app
npm install
npm run content        # generates public/content/ from the question generators (git-ignored)
npm run build          # type-check + production build into app/dist/
```

Hosting in a sub-folder (for example GitHub Pages at `https://<you>.github.io/dao-hoc-tap/`):

```bash
BASE_PATH=/dao-hoc-tap/ npm run build
```

`app/dist/` is the whole site. It holds only the app and the original generated questions: the textbook PDFs
in `assets/` are never part of it.

## 2. Host it (any static HTTPS host)

The iPad needs **HTTPS** to install the app and to keep it offline. Any of these work; pick one:

- **Cloudflare Pages** or **Netlify**: create a site and drag the `app/dist` folder onto the "deploy" page.
  Free; you get an `https://…pages.dev` / `https://…netlify.app` address.
- **GitHub Pages**: push `app/dist` to a `gh-pages` branch (build with `BASE_PATH=/<repo>/`).

**Current site:** https://dao-hoc-tap.netlify.app (Netlify site `dao-hoc-tap`). To publish a new version, run
`npm run content && npm run build` in `app/`, then drag `app/dist` onto the site's **Deploys** page in Netlify.
Deploy only `app/dist`, never the whole repository: that would upload the textbook PDFs in `assets/`.

No special server settings are needed. If the host offers "single-page app" redirects, they are not
required either (the app has one page).

## 3. Install on the iPad (iPadOS Safari)

1. Open the address in **Safari** (not another browser: only Safari can add web apps to the home screen).
2. Wait on the home screen of the app for about a minute on Wi-Fi: it is downloading every lesson and
   picture (about 8 MB) for offline use.
3. Tap **Share** → **Add to Home Screen** → **Add**. The Mây-and-island icon appears.
4. Open it from the home screen from now on. It runs full screen and works with no network.
5. In the app: **Bố mẹ** → create your PIN → set the daily limit.

## 4. Keeping his progress safe

Progress lives only on that iPad. It survives app updates, but it is lost if Safari's website data is
cleared or the app is removed from the home screen. In **Bố mẹ → Sao lưu**, tap **Tải bản sao lưu** now
and then and save the file to Files or iCloud Drive. **Chọn tệp sao lưu** brings it back on this or another
iPad.

## 5. Updating

Build and upload `app/dist` again. The next time he opens the app with a network it fetches the new version
in the background and uses it from the following launch. His island and progress are kept; question ids
from lessons that no longer exist are dropped from his history.

## Checks before uploading

```bash
python -m pytest tests -q                   # content generators and package
cd app && npx vitest run && npx tsc -b      # game rules and types
npx playwright test                         # iPad-sized WebKit, incl. offline launch
```
