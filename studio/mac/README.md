# Dizzy Studio for Mac

`./build.sh` makes `build/Dizzy Studio.app` and `build/Dizzy-Studio-1.0.0-alpha-mac.dmg`. `./build.sh app` makes only the app. Nothing is uploaded.

- `shell/`: the window (Electron, so the studio runs in the same engine it is tested in. Safari's engine puts pinned bars in the wrong place inside scaled phones).
- `setup/`: the page of the first start. `../engine/fetch.py` does the work behind it.
- The model comes from the public `suriyanarayananrs/dizzy-ui:alpha` on ollama.com, over plain HTTPS, checked byte for byte. Ollama is not needed. If Ollama already has it, the app takes a copy that uses no extra disk space.
- `../engine/gguf.py` runs that file with llama.cpp's own server, which is inside the app. In this repo the studio still runs on MLX; `DIZZY_GGUF`, `DIZZY_MMPROJ`, `DIZZY_LLAMA` and `DIZZY_HOME` switch it.
- Everything people make is in `~/Library/Application Support/Dizzy Studio` (`projects`, `models`, `engine.log`, `model.log`).
- With no Chrome, Edge, Brave or Chromium on the Mac, the first start also gets Google's small headless browser (106 MB).
- Not in the app: speaking instead of typing (its library is large), and the trainings of runs 8 and 19. The released model does every job.
- Free signing only: people allow the app once in System Settings, Privacy & Security, Open Anyway.
- To try it without your own data: `DIZZY_HOME=/some/empty/folder "build/Dizzy Studio.app/Contents/MacOS/Dizzy Studio"`.

## Example projects
On the first start the app puts five example projects into the folder "Examples" (`engine/home.py`, `examples()`), once: a deleted example stays away.
They are designed by hand in `../examples/apps.js`, not by the model. After a change run `python ../examples/build.py [folder for pictures]`, look at the pictures, then `./build.sh`.
