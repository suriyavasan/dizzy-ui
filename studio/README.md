# Dizzy Studio
The app around the model. It plans an app, asks the model for one screen at a time, draws and measures every screen in a hidden browser, and puts right what it can.

- `engine/`: the Python part. `server.py` answers this computer only. `gguf.py` runs the model with llama.cpp, `browser.py` draws and measures, `orchestrator.py` holds the jobs.
- `prototype/`: the page people use, without a build step. `kit/` is the component library.
- `examples/`: five example projects, designed by hand.
- `mac/build.sh` and `windows/build.py`: make the installers. Each folder has its own README.
- `engine/tests/`: `python tests/all.py t_unit.py t_kit.py` runs checks with a stand-in for the model (it needs `mac/requirements.txt` and Chrome or Edge).

Projects are kept on the person's own computer and the model runs there. What goes online:
- The model, once, from ollama.com.
- Fonts, from Google Fonts.
- Photo search (Wikimedia Commons, Openverse, or Pexels with a key): only the words of the picture, such as "ramen bowl". A project can be set to use only the photos that come with the app.
- The online planning helper: off until it is switched on. Then the idea and the plan go to free public services, or to a service of the person's own.
- Web pages and Wikipedia, when they are given or looked up as a source.

Other people's work in here: `engine/refs-LICENSE.txt`, `prototype/library/icons/LICENSES.md`, `prototype/library/photos/LICENSES.md`, `mac/licences`.
