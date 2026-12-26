// Dizzy Studio: one window around the studio. It starts the engine that is inside the app, gets the model on the first start, and ends
// everything when it is closed.
const { app, BrowserWindow, Menu, dialog, ipcMain, session, shell } = require('electron')
const { spawn } = require('child_process'), fs = require('fs'), net = require('net'), path = require('path'), readline = require('readline')

const files = process.resourcesPath, first = 8793, win32 = process.platform === 'win32'
const home = process.env.DIZZY_HOME || path.join((win32 && process.env.LOCALAPPDATA) || app.getPath('appData'), 'Dizzy Studio')   // Windows: the folder that is never copied to a server, the model is large
app.setPath('userData', path.join(home, 'window'))   // what the window itself keeps stays in the same folder, apart from the projects
let win, engine = null, fetcher = null, port = first, leaving = false, info = {}, now = ['wait', ''], again = 'look'
const here = u => { try { const x = new URL(u); return x.protocol === 'http:' && x.host === `127.0.0.1:${port}` } catch { return false } }
const web = u => /^(https?|mailto):/i.test(u)

// ---------------------------------------------------------------- the parts inside the app
function python(script, args = [], out = 'pipe') {
  const env = Object.fromEntries(Object.entries(process.env).filter(([k]) => !k.startsWith('PYTHON')))
  Object.assign(env, { DIZZY_HOME: home, DIZZY_SPEECH: path.join(home, 'speech'), DIZZY_APP: String(process.pid), DIZZY_PORT: String(port), DIZZY_LLAMA: path.join(files, 'llama', win32 ? 'llama-server.exe' : 'llama-server'), DIZZY_GGUF: path.join(home, 'models', 'dizzy.gguf'), DIZZY_MMPROJ: path.join(home, 'models', 'eyes.gguf') })
  const p = spawn(win32 ? path.join(files, 'python', 'python.exe') : path.join(files, 'python', 'bin', 'python3'), ['-B', '-s', ...(win32 ? ['-X', 'utf8'] : []), path.join(files, 'studio', 'engine', script), ...args], { env, cwd: home, windowsHide: true, stdio: ['ignore', out, out === 'pipe' ? 'ignore' : out] })
  p.on('error', () => { if (!leaving) fail('A part of the app could not be started. Download Dizzy Studio again and replace this copy.') })
  return p
}
/** Runs a script and hands over every line of JSON it prints. */
const lines = (p, each) => new Promise(done => {
  const r = readline.createInterface({ input: p.stdout }); let open = 2; const end = () => --open || done()
  r.on('line', l => { try { each(JSON.parse(l)) } catch {} }); r.on('close', end); p.on('close', end)
})
async function look() {
  show('wait'); let d = null; await lines(python('fetch.py', ['check']), x => { d = x })
  if (leaving) return
  if (!d || d.error) return fail(d?.error || 'A part of the app could not be started. Download Dizzy Studio again and replace this copy.')
  info = d; d.ready ? start() : show('ask')
}
async function get() {
  if (fetcher) return
  show('get'); let wrong = '', ok = false; fetcher = python('fetch.py', ['get'])
  await lines(fetcher, d => { if (d.error) wrong = d.error; else if (d.ok) ok = true; else { win?.webContents.send('progress', d); if (d.total) win?.setProgressBar(d.done / d.total) } })
  fetcher = null; if (leaving) return
  win?.setProgressBar(-1); ok ? start() : fail(wrong || 'The download stopped. Try again and it goes on from this point.', 'get')
}
/** The page keeps small settings for its address, so the same port is used whenever it is free. */
const free = p => new Promise(r => { const s = net.createServer(); s.once('error', () => r(p < first + 20 ? free(p + 1) : p)); s.listen(p, '127.0.0.1', () => s.close(() => r(p))) })
async function start() {
  if (engine) return
  show('start'); port = await free(first); const log = fs.openSync(path.join(home, 'engine.log'), 'w'), p = engine = python('server.py', [], log); fs.closeSync(log)
  p.on('exit', () => { if (leaving || engine !== p) return; engine = null; fail('The engine stopped. Your projects are safe.', 'start') })
  for (let i = 0; i < 300 && engine === p; i++) {
    try { if ((await fetch(`http://127.0.0.1:${port}/api/hello`)).ok) return win?.loadURL(`http://127.0.0.1:${port}/`) } catch {}
    await new Promise(r => setTimeout(r, 200))
  }
  if (engine === p) { engine = null; p.kill(); fail('The engine did not answer.', 'start') }
}

// ---------------------------------------------------------------- the page before the studio
const setup = path.join(files, 'setup', 'index.html')
function show(state, words = '') {
  now = [state, words]; if (!win) return
  if (win.webContents.getURL().startsWith('file:') && !win.webContents.isLoading()) win.webContents.send('show', ...now, info); else win.loadFile(setup)
}
function fail(words, next = 'look') { again = next; show('wrong', words) }
ipcMain.on('app', (e, m) => {
  if (!e.senderFrame?.url.startsWith('file:')) return
  if (m === 'ready') e.sender.send('show', ...now, info)
  if (m === 'get') get()
  if (m === 'again') ({ look, get, start })[again]()
  if (m === 'log') shell.showItemInFolder(path.join(home, 'engine.log'))
})

// ---------------------------------------------------------------- the window
function open() {
  let last = {}; const note = path.join(home, 'window.json'); try { last = JSON.parse(fs.readFileSync(note, 'utf8')) } catch {}
  win = new BrowserWindow({ width: last.width || 1440, height: last.height || 900, minWidth: 900, minHeight: 620, title: 'Dizzy Studio', backgroundColor: '#f4bc98', show: !process.env.DIZZY_QUIET, webPreferences: { preload: path.join(__dirname, 'preload.js'), spellcheck: false } })
  if (process.env.DIZZY_QUIET) win.showInactive()
  if (last.full) win.maximize()
  win.on('page-title-updated', e => e.preventDefault())
  win.on('close', () => { const b = win.getNormalBounds(); try { fs.writeFileSync(note, JSON.stringify({ width: b.width, height: b.height, full: win.isMaximized() })) } catch {} })
  win.on('closed', () => { win = null })
  const c = win.webContents
  c.setWindowOpenHandler(({ url }) => { if (web(url)) shell.openExternal(url); return { action: 'deny' } })
  c.on('will-navigate', (e, u) => { if (here(u)) return; e.preventDefault(); if (web(u)) shell.openExternal(u) })
  c.on('will-prevent-unload', e => e.preventDefault())
  c.on('render-process-gone', (_, d) => { if (!leaving && d.reason !== 'clean-exit') win?.reload() })
  look()
}
function menu() {
  const go = d => () => { const f = path.join(home, d); fs.mkdirSync(f, { recursive: true }); shell.openPath(f) }
  Menu.setApplicationMenu(Menu.buildFromTemplate([
    ...(win32 ? [] : [{ role: 'appMenu' }]),
    { label: 'File', submenu: [{ label: `Show My Projects in ${win32 ? 'File Explorer' : 'Finder'}`, click: go('projects') }, { label: `Show the Model in ${win32 ? 'File Explorer' : 'Finder'}`, click: go('models') }, { type: 'separator' }, { role: win32 ? 'quit' : 'close' }] },
    { role: 'editMenu' },
    { label: 'View', submenu: [{ label: 'Reload', accelerator: 'CmdOrCtrl+R', click: () => { if (here(win?.webContents.getURL() || '')) win.reload() } }, { role: 'togglefullscreen' }] },
    ...(win32 ? [{ label: 'Help', submenu: [{ role: 'about' }] }] : [{ role: 'windowMenu' }]),
  ]))
}
if (!app.requestSingleInstanceLock()) app.quit()
else {
  fs.mkdirSync(home, { recursive: true })
  app.on('second-instance', () => { if (win?.isMinimized()) win.restore(); win?.focus() })
  app.whenReady().then(() => {
    app.setAboutPanelOptions({ applicationName: 'Dizzy Studio', applicationVersion: '1.0 Alpha', version: '', copyright: 'Draws phone screens on your own computer.' })
    session.defaultSession.setPermissionRequestHandler((_, what, done) => done(['clipboard-sanitized-write', 'clipboard-read', 'fullscreen'].includes(what)))
    menu(); open()
  })
  app.on('window-all-closed', () => app.quit())
  app.on('will-quit', e => {
    leaving = true; fetcher?.kill(); const p = engine; engine = null
    if (!p || p.exitCode !== null) return
    e.preventDefault(); const hard = setTimeout(() => p.kill('SIGKILL'), 4000); p.once('exit', () => { clearTimeout(hard); app.exit(0) }); p.kill()
  })
}
