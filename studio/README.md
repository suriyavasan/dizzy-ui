# Dizzy Studio
The app around the model. It plans an app, asks the model for one screen at a time, draws and measures every screen in a hidden browser, and puts right what it can.

- `engine/`: the Python part. `server.py` answers this computer only. `gguf.py` runs the model with llama.cpp, `browser.py` draws and measures, `orchestrator.py` holds the jobs.
- `prototype/`: the page people use, without a build step. `kit/` is the component library.
- `engine/craft.py`, `engine/js/craft.js`: components that the local model writes for one app. The structure is given, the look is its own, and what cannot be used is refused and tried again.
- `engine/pages.py`, `engine/world.py`: how common pages are built (about 46 kinds, a few layouts each), and the things, prices and people that all pages of an app share. The app does the sums.
- `engine/examples.py`: similar apps. Two general words go to the App Store search; up to three apps are looked at (free online eyes first, otherwise the local model, about 25 seconds each). Only how pages are arranged is kept, never pictures, names or words. On from the start, off for private projects and in the settings of the agent.
- `engine/review.py`: the agent looks at a page it has drawn, puts right what it notices and holds the old and the new page side by side, round by round. The new one stays only if it wins with the places changed too. All on this computer. Set in Memory and settings; `engine/tests/real_loop.py` and `real_review.py` try it with the real model.
- `engine/skillset.py`, `engine/skills/*.md`: 14 short design skills with sources and licences (`mac/licences/Design-skills.txt`). At most two go into a page. People can add their own; scripts in added files are never read or run.
- `examples/`: five example projects, designed by hand.
- `mac/build.sh` and `windows/build.py`: make the installers. Each folder has its own README.
- `engine/free.py`: pages the agent designs itself (`brand.draw = 'free'`, the default for new projects). A free online model gives the app one idea and each page its blocks; the local designer draws the page as HTML; it is measured, repaired, compared and looked at. What the pages have in common is kept in `brand.art` (colours, letters, rules, HTML of header, row and button) and given to every later page. Without internet the model on this computer finds the idea.
- `engine/drawn/`: turns the names the designer writes (icons, photos, charts, maps) into drawings, as its training data expects.
- `engine/tests/`: `python tests/all.py t_unit.py t_kit.py` runs checks with a stand-in for the model (it needs `mac/requirements.txt` and Chrome or Edge).

Projects are kept on the person's own computer and the model runs there. What goes online:
- The model, once, from ollama.com.
- Fonts, from Google Fonts.
- Photo search (Wikimedia Commons, Openverse, or Pexels with a key): only the words of the picture, such as "ramen bowl". A project can be set to use only the photos that come with the app.
- The online planning helper: on once the terms on the welcome page are accepted, and off with one click (Help, Online Help). While it is on, the idea and the plan go to free public services, or to a service of the person's own. The terms are in `mac/setup/terms.html`; a new version number there asks everyone again.
- Web pages and Wikipedia, when they are given or looked up as a source.

Other people's work in here: `engine/refs-LICENSE.txt`, `prototype/library/icons/LICENSES.md`, `prototype/library/photos/LICENSES.md`, `mac/licences`.
