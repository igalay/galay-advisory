# GALAY AI Lab

Run `python3 lab/build.py` from the repository root with BeautifulSoup 4 installed. The independent static output is `dist-lab/`. It reuses the ten articles and privacy text from `ai/`. The main production build in `dist/` must exist before running `node lab/check.cjs` and `node lab/check.cjs --webkit` with Playwright.

Upload only the generated files to ai.igalay.com. Keep server configuration, robots.txt, existing PHP handlers, Telegram configuration and storage in place. Do not mirror-delete the directory. Build the Telegram receiver separately with `python3 hosting/build_bot.py /path/outside/public/platon-v1.php` against a production main build.

The demos use local calculations and a prepared transcript. No model endpoint or CSV upload is involved. Prices are linked to igalay.com/ai.html. Telegram reads offer prices from assets/advisory-v21.js at build time.
