#!/bin/bash
# Makes "Dizzy Studio.app" and its .dmg in studio/mac/build.   build.sh        the app people get
#                                                             build.sh app    only the app, no .dmg
# Needs Xcode's command line tools and uv. Nothing is uploaded.
set -euo pipefail
VERSION=1.1.0; NUMBER=2
ELECTRON=v45.8.2; ELECTRON_SHA=4b70082b29acbb746d1a0d4f20290ca7f988f2c07a29a2082b2b3b88bac79b1e
LLAMA=b13722; LLAMA_SHA=40ba871e5613e1df7121c0504a08c8e582508b2f368bdb7fa99dc828b25f01c7
HERE="$(cd "$(dirname "$0")" && pwd)"; STUDIO="$HERE/.."; ROOT="$HERE/../.."; OUT="${OUT:-$HERE/build}"; KIND="${1:-dmg}"
CACHE="$OUT/cache"; APP="$OUT/Dizzy Studio.app"; R="$APP/Contents/Resources"
mkdir -p "$CACHE"; rm -rf "$APP"; mkdir -p "$APP/Contents/MacOS" "$R/studio/engine" "$R/licences"

echo "1 Python"
if [ ! -x "$CACHE/python/bin/python3" ] || ! cmp -s "$HERE/requirements.txt" "$CACHE/python.txt"; then
  rm -rf "$CACHE/python"; uv python install --quiet 3.13
  FROM="$(uv python find --managed-python 3.13)"; cp -R "$(dirname "$(dirname "$(realpath "$FROM")")")" "$CACHE/python"; PY="$CACHE/python"; L="$PY/lib/python3.13"
  rm -f "$L/EXTERNALLY-MANAGED"
  MACOSX_DEPLOYMENT_TARGET=14.0 uv pip install --quiet --python "$PY/bin/python3" --python-platform aarch64-apple-darwin --only-binary :all: --link-mode copy -r "$HERE/requirements.txt"
  rm -rf "$PY/include" "$PY/share" "$PY"/lib/{tcl*,tk*,itcl*,thread*,pkgconfig} "$PY"/lib/lib{tcl,tk}* "$L"/{idlelib,tkinter,turtledemo,ensurepip,test,config-3.13-darwin,lib2to3,turtle.py} "$L"/lib-dynload/_tkinter* "$L"/site-packages/{pip,pip-*,README.txt}
  find "$PY/bin" -type f ! -name python3.13 -delete; find "$PY/bin" -type l ! -name python3 -delete; find "$PY" -name __pycache__ -type d -prune -exec rm -rf {} +
  # uv writes the folder of this Mac into two places
  install_name_tool -id "@rpath/libpython3.13.dylib" "$PY/lib/libpython3.13.dylib" 2>/dev/null; LC_ALL=C sed -i '' "s#/Users/$(id -un)[^' \"]*#/install#g" "$L"/_sysconfigdata__darwin_darwin.py
  cp "$HERE/requirements.txt" "$CACHE/python.txt"
fi
cp -R "$CACHE/python" "$R/python"

echo "2 llama.cpp"
T="$CACHE/llama-$LLAMA.tar.gz"
[ -f "$T" ] || curl -fsSL -o "$T" "https://github.com/ggml-org/llama.cpp/releases/download/$LLAMA/llama-$LLAMA-bin-macos-arm64.tar.gz"
echo "$LLAMA_SHA  $T" | shasum -a 256 -c - >/dev/null
rm -rf "$CACHE/llama"; mkdir "$CACHE/llama"; tar xzf "$T" -C "$CACHE/llama" --strip-components 1; mkdir "$R/llama"
for f in llama-server libllama-server-impl libllama-common.1 libmtmd.1 libllama.1 libggml.1 libggml-cpu.1 libggml-blas.1 libggml-metal.1 libggml-rpc.1 libggml-base.1; do
  [ -e "$CACHE/llama/$f" ] || f="$f.dylib"; cp -L "$CACHE/llama/$f" "$R/llama/$f"; done
cp "$CACHE/llama/LICENSE" "$R/licences/llama.cpp.txt"

echo "3 The studio"
cd "$STUDIO/engine"; for f in *.py; do case "$f" in fake.py|build_icons.py|speech_*.py) ;; *) cp "$f" "$R/studio/engine/";; esac; done
cp -R refs.json refs-LICENSE.txt js vendor skills drawn "$R/studio/engine/"; rm -rf "$R/studio/engine/drawn/__pycache__"; cp -R "$STUDIO/prototype" "$R/studio/prototype"; mkdir "$R/studio/examples"; cp -R "$STUDIO/examples/projects" "$R/studio/examples/projects"; find "$R/studio" \( -name .DS_Store -o -name __pycache__ \) -prune -exec rm -rf {} +
sleep 1; touch "$R/studio/prototype/kit/catalogue.txt"   # newer than the parts, so nobody tries to write it again inside the app
mkdir -p "$R/qwen-ui-test/bench" "$R/dataset/eval_local"; cp "$ROOT/dataset/eval_local/ui_audit.py" "$R/dataset/eval_local/"
python3 -c 'import json,sys; json.dump({"system": json.load(open(sys.argv[1]))["system"]}, open(sys.argv[2], "w"))' "$ROOT/qwen-ui-test/bench/benchmark_v1.json" "$R/qwen-ui-test/bench/benchmark_v1.json"
cp -R "$HERE/setup" "$R/setup"; cp "$HERE/icon.icns" "$R/icon.icns"; cp "$HERE/licences/"* "$R/licences/"
# Nothing personal may leave this Mac inside the app
if /usr/bin/grep -rniE '/Users/[a-z]|suriya[a-z]*@|gmail\.com|mobbin|sk-[a-z0-9]{16}|gsk_[a-z0-9]{8}' "$R/studio" "$R/dataset" "$R/qwen-ui-test" "$R/setup" | cut -c1-200 | grep .; then echo "Personal data found: stopped."; exit 1; fi
if [ -e "$R/studio/engine/pictures.json" ] || [ -e "$R/studio/projects" ]; then echo "Private files found: stopped."; exit 1; fi

"$R/python/bin/python3" -m compileall -q -s "$R" -p Dizzy --invalidation-mode unchecked-hash "$R/python/lib" "$R/studio/engine" "$R/dataset" >/dev/null || true   # it starts faster, and nothing is written into the app later

echo "4 The window"
E="$CACHE/electron-$ELECTRON.zip"; [ -f "$E" ] || curl -fsSL -o "$E" "https://github.com/electron/electron/releases/download/$ELECTRON/electron-$ELECTRON-darwin-arm64.zip"
echo "$ELECTRON_SHA  $E" | shasum -a 256 -c - >/dev/null
X="$CACHE/electron"; rm -rf "$X"; mkdir "$X"; ditto -xk "$E" "$X"; cp "$X/LICENSE" "$R/licences/Electron.txt"; cp "$X/LICENSES.chromium.html" "$R/licences/Chromium.html"
C="$APP/Contents"; mv "$X/Electron.app/Contents/Frameworks" "$C/"; mv "$X/Electron.app/Contents/MacOS/Electron" "$C/MacOS/Dizzy Studio"; mv "$X/Electron.app/Contents/Info.plist" "$C/"; mv "$X/Electron.app/Contents/PkgInfo" "$C/"; rm -rf "$X"
mkdir "$R/app"; cp "$HERE/shell/"* "$R/app/"
find "$C/Frameworks/Electron Framework.framework/Versions/A/Resources" -name '*.lproj' ! -name 'en*.lproj' -prune -exec rm -rf {} +; mkdir -p "$R/en.lproj"
pl() { /usr/libexec/PlistBuddy -c "$2" "$1/Contents/Info.plist" >/dev/null 2>&1; }
put() { pl "$1" "Set :$2 $3" || pl "$1" "Add :$2 string $3"; }
ID=com.suriyavasan.dizzystudio
for K in "" " (GPU)" " (Plugin)" " (Renderer)"; do
  F="$C/Frameworks/Dizzy Studio Helper$K.app"; mv "$C/Frameworks/Electron Helper$K.app" "$F"; mv "$F/Contents/MacOS/Electron Helper$K" "$F/Contents/MacOS/Dizzy Studio Helper$K"
  put "$F" CFBundleExecutable "Dizzy Studio Helper$K"; put "$F" CFBundleName "Dizzy Studio Helper$K"; put "$F" CFBundleDisplayName "Dizzy Studio Helper$K"; put "$F" CFBundleIdentifier "$ID.helper"; done
for K in "CFBundleExecutable Dizzy Studio" "CFBundleName Dizzy Studio" "CFBundleDisplayName Dizzy Studio" "CFBundleIdentifier $ID" "CFBundleShortVersionString $VERSION" "CFBundleVersion $NUMBER" "CFBundleIconFile icon" "LSMinimumSystemVersion 14.0" "LSApplicationCategoryType public.app-category.graphics-design"; do
  put "$APP" "${K%% *}" "${K#* }"; done
for K in ElectronAsarIntegrity NSMicrophoneUsageDescription NSCameraUsageDescription NSAudioCaptureUsageDescription NSBluetoothAlwaysUsageDescription NSBluetoothPeripheralUsageDescription; do pl "$APP" "Delete :$K" || true; done

echo "5 Signing (free kind: Apple is not asked, so people confirm once in System Settings)"
xattr -cr "$APP"
find "$R" -type f \( -name '*.so' -o -name '*.dylib' -o -perm +111 \) -print0 | while IFS= read -r -d '' f; do file -b "$f" | grep -q Mach-O && codesign --force --sign - --timestamp=none "$f" 2>/dev/null || true; done
for f in "$C/Frameworks/"*.framework "$C/Frameworks/"*.app; do codesign --force --deep --sign - --timestamp=none "$f" 2>/dev/null; done
codesign --force --sign - --timestamp=none "$APP" 2>/dev/null; codesign --verify --deep --strict "$APP"
if /usr/bin/grep -rlE "/Users/$(id -un)" "$APP"; then echo "The name of this Mac's user is in the app: stopped."; exit 1; fi
du -sh "$APP" | cut -f1
[ "$KIND" = app ] && exit 0

echo "6 The .dmg"
D="$OUT/dmg"; rm -rf "$D"; mkdir "$D"; cp -Rc "$APP" "$D/"; ln -s /Applications "$D/Applications"; cp "$HERE/Open me first.txt" "$D/"
DMG="$OUT/Dizzy-Studio-$VERSION-alpha-mac.dmg"; rm -f "$DMG"; hdiutil create -quiet -volname "Dizzy Studio" -srcfolder "$D" -fs APFS -format ULFO "$DMG"; rm -rf "$D"
hdiutil verify -quiet "$DMG"; (cd "$OUT" && shasum -a 256 "$(basename "$DMG")" | tee "$(basename "$DMG").sha256"); ls -lh "$DMG" | awk '{print $5}'
