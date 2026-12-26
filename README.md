# Dizzy UI, alpha 0.1

Describe a mobile screen in words and get it back as an HTML page. It runs on your own computer through Ollama.

## You need
- [Ollama](https://ollama.com/download) and Python 3.9 or newer
- About 7 GB of free disk space and 16 GB of memory
- Internet when you view a page: the styling (Tailwind) loads from cdn.tailwindcss.com

## Install
Download this repository, then in its folder run:
```
./install.sh
```
On Windows: `ollama pull suriyanarayananrs/dizzy-ui:alpha`

Tested so far on one Mac only (M2 Pro, 16 GB, Ollama 0.40). Windows and Linux are untested.

## Draw a screen
```
python3 -m dizzy design "iOS app 'Fern', a plant care app. Design the home screen: today's watering tasks, a list of plants with photos, and a tab bar."
```
A screen takes about 45 to 95 seconds on an M2 Pro Mac. The preview opens in your browser. Files are saved in `out/`: `screen.html` (the result), `raw.html` (exactly what the model wrote), `preview.html`, `brief.txt`.

- `--png` also saves a screenshot (needs Chrome)
- `--tries 5` allows more redraws when a page comes out broken (default 3)

Good briefs name the platform (iOS or Android), the app and what it does, and list what must be on the screen.

`ollama run suriyanarayananrs/dizzy-ui:alpha` works too, but icons, charts, maps and photos then show up as empty tags. The `dizzy` command draws them in.

## Review a screenshot (experimental)
Its quality has not been measured. In our one test it named two small faults and missed the biggest one (every chat bubble on the same side).
```
python3 -m dizzy critique screenshot.png --platform ios
```

## Known problems
- One screen at a time, phone size only (390x844). Pages are static mock-ups, not working apps.
- Photos are grey placeholders on purpose.
- Weakest screens: settings, checkout, chat and edit profile. Expect overlapping labels, content behind the bottom bar, or bubbles on the wrong side.
- Some pages come out broken. `dizzy` spots the worst (cut off, no styling, nearly blank) and draws again; smaller layout faults get through.
- Results differ every time. Draw two or three and keep the best.
- Check names, prices, dates and totals: the model makes them up and they may not add up.

## How it was trained
Qwen3.5-9B, fine-tuned on mobile design pages and critiques. Much of that data was written by other AI models, and part of it is based on real app screenshots. The data is not published.

## Licences
Apache 2.0 (`LICENSE`). Icons: `LICENSE-lucide.txt`. Details in `NOTICE`.
