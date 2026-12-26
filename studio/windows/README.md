# Dizzy Studio for Windows
The same studio as on a Mac, in one installer of its own. `build.py` puts it together, GitHub runs it on its own Windows machine (`.github/workflows/windows.yml`) and then `check.py` installs it, downloads the real model and uses it.

- **What is different** is in `../engine/pc.py`: file locks, ending together, the key store, reading Word and PDF files. `words.py` turns the Mac words and shortcut names into Windows ones in the copy that is shipped.
- **Where things are:** the app in `%LOCALAPPDATA%\Programs\Dizzy Studio`, projects and the model in `%LOCALAPPDATA%\Dizzy Studio`. No administrator is needed. Uninstalling keeps the projects and asks about the model.
- **Graphics card:** llama.cpp uses Vulkan, so cards from NVIDIA, AMD and Intel work without extra software. When that fails, the processor does the work alone.
- **Not signed.** Windows says once that it does not know the maker: More info, then Run anyway.
