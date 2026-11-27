# Lumipom — official website

The public marketing website for Sunimori's iOS game **Lumipom** (团团连 / 團團連 in Chinese), a cozy link-match puzzle with a living pet on the board. Planned production domain: https://lumipom.com/.

Status: the game is **not released yet**. The site says "Coming soon to the App Store" and carries no store link (`STORE_URL = None` in `content.py`). This repository is local only so far: no GitHub repository, no remote, no DNS and no deployment have been set up.

## Pages

- `/` — hero, what the game is, six feature blocks, three phone screenshots, free-to-play note, closing block with the app icon and the studio link.
- `/privacy/` — privacy policy, effective 27 November 2026.
- `/support/` — FAQ and the contact address `support@sunimori.com`.
- `404.html`, `robots.txt`, `sitemap.xml`, `app-ads.txt`, `CNAME`.

## Languages

English (default and fallback), Japanese, Korean, Simplified Chinese, Traditional Chinese, Spanish, French, German, Italian, Brazilian Portuguese and Russian — the same 11 languages as the game.

Pages are rendered in English. `dist/app.js` then swaps every element that has a `data-t`, `data-label` or `data-alt` attribute for the visitor's language, using the generated `dist/locales.js`. The language is chosen in this order: `?lang=` in the URL, the visitor's earlier choice (browser local storage, key `lumipom.language`), the browser's languages, English. Without JavaScript the site stays in English.

## Edit and preview

Python 3.9+; no packages, framework, build-time credentials or runtime services.

```sh
python3 build.py
python3 check.py
python3 -m http.server 18923 --bind 127.0.0.1 --directory dist
```

Then open http://127.0.0.1:18923/ (add `?lang=ja` and so on to force a language).

- `content.py`: site constants (`DOMAIN`, `STORE_URL`, `APP_ADS`, policy URLs), the language list, and the English and Simplified Chinese copy.
- `extra_locales.py`: the other nine languages. Every language must have exactly the same keys.
- `build.py`: shared layout and the four pages; also writes `locales.js`, `CNAME`, `robots.txt`, `sitemap.xml`, `app-ads.txt` and `.nojekyll`.
- `dist/style.css`, `dist/app.js`: styling and language switching (hand-written, tracked).
- `dist/assets/`: app icon, screenshots and pet art (tracked).
- `check.py`: all 11 languages complete and translated, no placeholder text, facts kept in every language (dates, numbers, names), internal links and anchors, assets present and used, no outside URLs except the studio site, Apple, the Google policy page and the support mailto, no inline scripts or styles, data files in sync, size budget (3 MB), credential patterns.

`dist/` is both the tracked static asset source and the generated page output. Do not delete it as a disposable build directory. Never copy the iOS project, private documentation, development configuration, simulator saves or raw diagnostic files into this repository.

The site makes no external requests: no CDN fonts, scripts or images, system font stacks only, and a `Content-Security-Policy` that allows same-origin files only. That is why there are no inline scripts or `style` attributes.

## Placeholders — replace before launch

- **Screenshots.** `dist/assets/shot-1.jpg`, `shot-2.jpg` and `shot-3.jpg` are placeholders made from development captures (`docs/screenshots/auto-1…3.png` in the game repository, Chinese UI). Replace them with the final store screenshots under the same three names: portrait phone screens, about 660 px wide (660 × 1435 fits without changes; for another size update the `width`/`height` in `build.py`). The home page uses exactly these three files and `check.py` enforces it.
- **Store link.** `STORE_URL = None`. See "At release".
- **Deployment.** Nothing is online yet. See "Deployment".

## At release

1. Set `STORE_URL` in `content.py` to the App Store page without a storefront, e.g. `https://apps.apple.com/app/id` followed by the app's numeric ID, so each visitor lands in their own storefront. The two "coming soon" badges on the home page become download links automatically, and `check.py` then requires them.
2. Revise the wording that still says "coming soon", in all 11 languages: `description`, `closing_title`, `closing_body`, `a8` (and `q8`), and the `coming` key if it is still used.
3. Re-read the privacy policy against the shipped build and update its effective date (`updated`) if anything changed. Change it in all 11 languages at once.
4. Replace the placeholder screenshots.

## Deployment

Intended setup, the same as the studio's other game sites: a public GitHub repository (not created yet) whose `main` branch publishes this website. `.github/workflows/pages.yml` rebuilds and validates the pages on every push to `main`, then uploads only `dist/` to GitHub Pages. Authentication uses GitHub's short-lived job identity; no stored deploy credential is needed. In the repository settings, Pages must use "GitHub Actions" as its source.

The game's own repository is separate. Website updates and fresh screenshots are reviewed and copied here explicitly; do not connect website publishing to the game's branches.

GitHub Pages custom domain: `lumipom.com` (`dist/CNAME`). DNS records it needs at the domain's DNS provider:

- apex `A` records: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
- `www` `CNAME`: `sunimori.github.io`

Preserve any email, verification and domain-connect records. Domain binding and HTTPS enforcement live in the repository's Pages settings; an Actions deployment does not configure them through the `CNAME` file alone.

`dist/app-ads.txt` authorises Google AdMob to sell the app's ad space. AdMob reads it from the domain in the App Store Marketing URL, so that URL must be `https://lumipom.com/`. The publisher line lives in `content.py` (`APP_ADS`, the studio's AdMob account) and `check.py` verifies the built file.

## Privacy policy

The policy describes the game as planned for release: no account, progress on the device, an optional iCloud key-value save record, purchases through Apple, device-to-device local co-op, optional rewarded ads from Google AdMob, no analytics or crash reporting of the studio's own, a general audience, and a static website without cookies. Revise it in all 11 languages whenever the app's data practices change.

## Assets and rights

The app icon and the pet, egg, boss and tile illustrations are Sunimori product assets, copied and downscaled from the game project. The three phone screenshots are development placeholders (see above).

Copyright © 2026 Sunimori. All rights reserved to the brand, game art and website content. Public source visibility does not grant permission to reuse product assets.
