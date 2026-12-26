# Dizzy Studio
The app around the model. It plans an app, asks the model for one screen at a time, draws and measures every screen in a hidden browser, and puts right what it can.

- `engine/`: the Python part. `server.py` answers this computer only. `gguf.py` runs the model with llama.cpp, `browser.py` draws and measures, `orchestrator.py` holds the jobs.
- `prototype/`: the page people use, without a build step. `kit/` is the component library.
- `examples/`: five example projects, designed by hand.
- `mac/build.sh` and `windows/build.py`: make the installers. Each folder has its own README.
- `engine/tests/`: `python tests/all.py t_unit.py t_kit.py` runs checks with a stand-in for the model (it needs `mac/requirements.txt` and Chrome or Edge).

Everything people make stays on their own computer. Two things go online only when they are switched on or used: the online planning helper, and searching for photos.

Other people's work in here: `engine/refs-LICENSE.txt`, `prototype/library/icons/LICENSES.md`, `prototype/library/photos/LICENSES.md`, `mac/licences`.
