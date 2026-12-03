#!/usr/bin/env python3
"""Trails in the Sky 1st Chapter (Asia & Global) — Android Porter GUI.

Single-repo wrapper around nx2android providing:
- Automatic engine bootstrap (reuses NX2A_DIR or ../nx2android, or clones work/nx2android @ 41cef539)
- Idempotent application of patches/nx2android.patch & profiles/01001E9023920000/
- Automatic Windows NuGet nuget.org source repair & missing tool check/download
- Single-pass shader build (6,600/6,600 shaders, zero Pass 2 capture)
- Zero-ADB Offline Bundle (.apk + single -data.tar) or optional Direct ADB Install
- Turnip .so / .zip auto-extraction, RomFS zstd compression, cross-region DLC (default ON), and top HUD bar (default ON)
"""
import argparse
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import zipfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent
NX2A_URL = 'https://github.com/G0zsilva/nx2android.git'
NX2A_COMMIT = '41cef5393f267bc8e8a910951b0c253fe2e8fb36'
PATCH_FILE = REPO_ROOT / 'patches' / 'nx2android.patch'
ASIA_PROFILE_SRC = REPO_ROOT / 'profiles' / '01001E9023920000'
MODS_DIR = REPO_ROOT / 'mods' / 'pchtxt'
WORK_DIR = REPO_ROOT / 'work'
DEFAULT_GAME_DIR = REPO_ROOT / 'put-game-files-here'
DEFAULT_DRIVERS_DIR = REPO_ROOT / 'drivers'
DEFAULT_OUT_DIR = REPO_ROOT / 'output'

ASIA_TID = '01001E9023920000'
GLOBAL_TID = '01002C9022770000'

ASIA_LANGUAGES = [
    ('Korean (ko)', 'ko'),
    ('Traditional Chinese (zh-Hant)', 'zh-Hant'),
    ('Simplified Chinese (zh-Hans)', 'zh-Hans'),
]
GLOBAL_LANGUAGES = [
    ('English (en-US)', 'en-US'),
    ('French (fr)', 'fr'),
    ('German (de)', 'de'),
    ('Spanish (es)', 'es'),
]
ALL_LANGUAGES = [
    ('Auto (Game Default)', ''),
    *ASIA_LANGUAGES,
    ('Japanese (ja)', 'ja'),
    *GLOBAL_LANGUAGES,
]
LANG_CODE_MAP = dict(ALL_LANGUAGES)

RUNTIME_MOD_FOLDERS = [
    'Disable DOF',
    'Disable Bloom',
    'Disable Shadow Blur',
    'Disable FXAA',
    'Remove Outlines',
]


def languages_for_title(title_id: str | None) -> list[tuple[str, str]]:
    """Return languages actually supported by the detected ROM region."""
    if title_id == ASIA_TID:
        return ASIA_LANGUAGES
    if title_id == GLOBAL_TID:
        return GLOBAL_LANGUAGES
    return ALL_LANGUAGES


def find_engine_dir():
    """Locate nx2android checkout: NX2A_DIR -> ../nx2android -> work/nx2android."""
    candidates = []
    if env_dir := os.environ.get('NX2A_DIR'):
        candidates.append(Path(env_dir).expanduser().resolve())
    candidates.append((REPO_ROOT.parent / 'nx2android').resolve())
    candidates.append((WORK_DIR / 'nx2android').resolve())
    for c in candidates:
        if (c / 'porter').is_dir() and (c / 'nxnative').is_dir():
            return c
    return (WORK_DIR / 'nx2android').resolve()


def venv_python(engine_dir: Path) -> Path:
    if os.name == 'nt':
        p = engine_dir / '.venv' / 'Scripts' / 'python.exe'
    else:
        p = engine_dir / '.venv' / 'bin' / 'python'
    return p


def resolve_vulkan_driver(path_str: str, log=print) -> Path | None:
    """Accept a .so directly or extract the arm64 Vulkan .so from a Turnip .zip archive."""
    if not path_str:
        return None
    p = Path(path_str).expanduser().resolve()
    if not p.is_file():
        raise FileNotFoundError(f'Vulkan driver not found: {p}')
    if p.suffix.lower() == '.so':
        return p
    if p.suffix.lower() == '.zip':
        out_dir = WORK_DIR / 'extracted_driver'
        out_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(p, 'r') as zf:
            so_members = [m for m in zf.infolist() if not m.is_dir() and m.filename.lower().endswith('.so')]
            if not so_members:
                raise ValueError(f'No .so Vulkan driver found inside archive: {p.name}')
            # Prefer freedreno / vulkan / arm64 libraries over auxiliary hooks
            def score(info):
                n = info.filename.lower()
                s = 0
                if 'freedreno' in n or 'turnip' in n or 'vulkan' in n:
                    s += 10
                if 'arm64' in n or 'aarch64' in n:
                    s += 5
                if 'libvulkan' in n:
                    s += 5
                return (s, info.file_size)
            best = max(so_members, key=score)
            out_name = Path(best.filename).name
            out_path = out_dir / out_name
            with zf.open(best, 'r') as src, open(out_path, 'wb') as dst:
                shutil.copyfileobj(src, dst)
            log(f'[driver] Extracted {out_name} from {p.name} -> {out_path}')
            return out_path
    raise ValueError(f'Unsupported Vulkan driver format (expected .so or .zip): {p.name}')


def detect_driver_in_dir(drivers_dir: Path) -> Path | None:
    if not drivers_dir.is_dir():
        return None
    sos = sorted(p for p in drivers_dir.iterdir() if p.is_file() and p.suffix.lower() == '.so')
    if sos:
        return sos[0]
    zips = sorted(p for p in drivers_dir.iterdir() if p.is_file() and p.suffix.lower() == '.zip')
    if zips:
        return zips[0]
    return None


def scan_game_folder(folder: Path) -> dict:
    """Fast local scan of game dumps, keys, and DLCs (no extraction)."""
    info = {
        'folder': str(folder),
        'keys': None,
        'region': 'Unknown',
        'title_id': None,
        'dumps': [],
        'dlc_same': 0,
        'dlc_foreign': 0,
        'dlc_total': 0,
    }
    if not folder.is_dir():
        return info
    pk = folder / 'prod.keys'
    if pk.is_file():
        info['keys'] = str(pk)
    exts = {'.nsp', '.xci', '.nsz', '.xcz'}
    tids_base = set()
    dlc_tids = []
    for p in sorted(folder.iterdir()):
        if not p.is_file() or p.suffix.lower() not in exts:
            continue
        info['dumps'].append(p.name)
        m = re.search(r'\[([0-9A-Fa-f]{16})\]', p.name)
        if m:
            tid = int(m.group(1), 16)
            low = tid & 0xFFF
            if low in (0x000, 0x800):
                tids_base.add(tid & ~0xFFF)
            else:
                dlc_tids.append(tid)
        elif 'dlc' in p.name.lower():
            dlc_tids.append(None)

    base_tid = None
    if int(ASIA_TID, 16) in tids_base:
        base_tid = int(ASIA_TID, 16)
        info['region'] = 'Asia (CLE)'
        info['title_id'] = ASIA_TID
    elif int(GLOBAL_TID, 16) in tids_base:
        base_tid = int(GLOBAL_TID, 16)
        info['region'] = 'Global (GungHo)'
        info['title_id'] = GLOBAL_TID
    elif tids_base:
        base_tid = next(iter(tids_base))
        info['title_id'] = f'{base_tid:016X}'
        info['region'] = f'Other ({info["title_id"]})'

    # Classify DLCs (filename [US] / [AS] hint when no hex tag in name)
    for t in dlc_tids:
        if t is not None and base_tid is not None:
            if ((t & ~0xFFF) - 0x1000) == base_tid:
                info['dlc_same'] += 1
            else:
                info['dlc_foreign'] += 1
        else:
            info['dlc_total'] += 1
    # Count untagged DLC files by filename heuristic if needed
    untagged_dlc = [n for n in info['dumps'] if 'dlc' in n.lower() and not re.search(r'\[[0-9A-Fa-f]{16}\]', n)]
    for n in untagged_dlc:
        nl = n.lower()
        if info['title_id'] == ASIA_TID and ('[us]' in nl or '[eu]' in nl):
            info['dlc_foreign'] += 1
        elif info['title_id'] == GLOBAL_TID and ('[as]' in nl or '[jp]' in nl):
            info['dlc_foreign'] += 1
        else:
            info['dlc_same'] += 1
    info['dlc_total'] = info['dlc_same'] + info['dlc_foreign']
    return info


def ensure_nuget_source(log=print):
    """On Windows, dotnet sometimes ships with an empty NuGet source list, breaking LibHac restore."""
    dotnet = shutil.which('dotnet')
    if not dotnet:
        return
    try:
        r = subprocess.run([dotnet, 'nuget', 'list', 'source'], capture_output=True, text=True, encoding='utf-8', errors='replace')
        if 'nuget.org' not in r.stdout.lower():
            log('[setup] Adding missing NuGet source: nuget.org ...')
            subprocess.run(
                [dotnet, 'nuget', 'add', 'source', 'https://api.nuget.org/v3/index.json', '-n', 'nuget.org'],
                check=False, capture_output=True, text=True, encoding='utf-8', errors='replace',
            )
    except OSError:
        pass


def run_step(cmd, cwd=None, log=print):
    log(f'$ {" ".join(str(x) for x in cmd)}')
    p = subprocess.Popen(
        [str(x) for x in cmd], cwd=str(cwd) if cwd else None,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding='utf-8', errors='replace', bufsize=1,
    )
    for line in p.stdout:
        log(line.rstrip('\n'))
    p.wait()
    if p.returncode != 0:
        raise RuntimeError(f'Command exited with code {p.returncode}: {cmd[0]}')


def prepare_engine(engine_dir: Path, log=print, download_tools: bool = False) -> Path:
    """Ensure nx2android is cloned at pinned commit, patched, profiled, and venv-ready."""
    if not (engine_dir / 'porter').is_dir():
        log(f'[setup] Cloning nx2android @ {NX2A_COMMIT[:8]} into {engine_dir} ...')
        engine_dir.parent.mkdir(parents=True, exist_ok=True)
        run_step(['git', 'clone', NX2A_URL, str(engine_dir)], log=log)
        run_step(['git', 'checkout', NX2A_COMMIT], cwd=engine_dir, log=log)

    # Apply unified patch idempotently
    if PATCH_FILE.is_file():
        rev = subprocess.run(
            ['git', 'apply', '--reverse', '--check', str(PATCH_FILE)],
            cwd=str(engine_dir), capture_output=True, text=True,
        )
        if rev.returncode == 0:
            log('[setup] Engine patch (patches/nx2android.patch) is already applied.')
        else:
            chk = subprocess.run(
                ['git', 'apply', '--check', str(PATCH_FILE)],
                cwd=str(engine_dir), capture_output=True, text=True,
            )
            if chk.returncode == 0:
                log('[setup] Applying patches/nx2android.patch ...')
                run_step(['git', 'apply', str(PATCH_FILE)], cwd=engine_dir, log=log)
            else:
                log('[setup] Note: engine checkout has local changes; skipping git apply.')

    # Sync Asian profile cleanly
    if ASIA_PROFILE_SRC.is_dir():
        dst = engine_dir / 'nxnative' / 'dm' / 'games' / ASIA_TID
        dst.mkdir(parents=True, exist_ok=True)
        for src_file in sorted(ASIA_PROFILE_SRC.iterdir()):
            if src_file.is_file() and src_file.name != '__pycache__':
                shutil.copy2(src_file, dst / src_file.name)
        log(f'[setup] Synced Asian profile ({ASIA_TID}) into {dst}')

    # Ensure virtualenv & requirements
    py = venv_python(engine_dir)
    if not py.is_file():
        log(f'[setup] Creating Python venv in {engine_dir / ".venv"} ...')
        run_step([sys.executable, '-m', 'venv', str(engine_dir / '.venv')], log=log)
        req = engine_dir / 'requirements.txt'
        if req.is_file():
            run_step([str(py), '-m', 'pip', 'install', '-r', str(req)], cwd=engine_dir, log=log)

    ensure_nuget_source(log=log)

    if download_tools:
        log('[setup] Checking / downloading missing build tools (NDK / .NET / adb)...')
        run_step([str(py), '-m', 'porter', 'tools', '--download', '--progress', 'lines'], cwd=engine_dir, log=log)

    return py


def build_porter_cmd(
    py: Path,
    game_dir: Path,
    keys_path: Path,
    out_dir: Path,
    language: str,
    driver_path: Path | None,
    shared_font: Path | None,
    romfs_zstd: bool,
    mt_replay: bool,
    allow_foreign_dlc: bool,
    delivery_mode: str,
    runtime_mods_dir: Path | None = None,
) -> list[str]:
    cmd = [
        str(py), '-m', 'porter', 'port', str(game_dir),
        '-k', str(keys_path),
        '-o', str(out_dir),
        '--progress', 'lines',
    ]
    if language:
        cmd += ['--language', language]
    if driver_path:
        cmd += ['--vulkan-driver', str(driver_path)]
    if shared_font:
        cmd += ['--shared-font', str(shared_font)]
    if mt_replay:
        cmd.append('--mt-replay')
    cmd.append('--romfs-zstd' if romfs_zstd else '--no-romfs-zstd')
    if allow_foreign_dlc:
        cmd.append('--allow-foreign-dlc')
    if runtime_mods_dir and Path(runtime_mods_dir).is_dir():
        cmd += ['--runtime-mods-dir', str(Path(runtime_mods_dir).expanduser().resolve())]

    # Clean first-launch runtime defaults (all live-adjustable in the in-game pause menu)
    cmd += [
        '--env', 'DM_RENDER_SCALE=1.0',
        '--env', 'DM_FPS_CEILING=0',
        '--setting', 'res=1',
        '--setting', 'rate=60',
        '--setting', 'detail=1',
        '--setting', 'fps=1',
    ]

    if delivery_mode == 'tar':
        cmd.append('--tar-pack')
    elif delivery_mode == 'adb':
        cmd.append('--install')

    return cmd


def run_check_cli(game_dir: Path, driver_arg: str | None) -> int:
    engine_dir = find_engine_dir()
    py = venv_python(engine_dir)
    scan = scan_game_folder(game_dir)
    drv_raw = driver_arg or (str(d) if (d := detect_driver_in_dir(DEFAULT_DRIVERS_DIR)) else '')
    drv_resolved = None
    drv_err = None
    if drv_raw:
        try:
            drv_resolved = str(resolve_vulkan_driver(drv_raw, log=lambda m: print(m)))
        except Exception as e:
            drv_err = str(e)
    report = {
        'repo_root': str(REPO_ROOT),
        'engine_dir': str(engine_dir),
        'engine_present': (engine_dir / 'porter').is_dir(),
        'venv_python': str(py),
        'venv_present': py.is_file(),
        'patch_file': str(PATCH_FILE),
        'patch_present': PATCH_FILE.is_file(),
        'asia_profile_present': (ASIA_PROFILE_SRC / 'game.tsv').is_file(),
        'game_scan': scan,
        'languages_for_detected': [code for _, code in languages_for_title(scan['title_id'])],
        'runtime_mods_dir': str(MODS_DIR) if MODS_DIR.is_dir() else None,
        'runtime_mods_available': [folder for folder in RUNTIME_MOD_FOLDERS if (MODS_DIR / folder).is_dir()],
        'driver_input': drv_raw or None,
        'driver_resolved': drv_resolved,
        'driver_error': drv_err,
    }
    print(json.dumps(report, indent=2))
    return 0 if not drv_err else 1


def launch_gui():
    import tkinter as tk
    from tkinter import filedialog, messagebox, scrolledtext, ttk

    class PorterApp(tk.Tk):
        def __init__(self):
            super().__init__()
            self.title('Trails in the Sky 1st Chapter — Android Porter')
            self.geometry('840x680')
            self.minsize(760, 600)

            self.engine_dir = find_engine_dir()
            self.proc: subprocess.Popen | None = None
            self.cancel_req = False
            self.log_q: queue.Queue = queue.Queue()

            self._init_vars()
            self._build_ui()
            self._refresh_scan()
            self.after(100, self._drain_queue)

        def _init_vars(self):
            self.v_game_dir = tk.StringVar(value=str(DEFAULT_GAME_DIR))
            self.v_keys = tk.StringVar(value=str(DEFAULT_GAME_DIR / 'prod.keys') if (DEFAULT_GAME_DIR / 'prod.keys').is_file() else '')
            det_drv = detect_driver_in_dir(DEFAULT_DRIVERS_DIR)
            self.v_driver = tk.StringVar(value=str(det_drv) if det_drv else '')
            self.v_font = tk.StringVar(value='')
            self.v_out_dir = tk.StringVar(value=str(DEFAULT_OUT_DIR))

            self.v_lang = tk.StringVar(value=ASIA_LANGUAGES[0][0])

            self.v_zstd = tk.BooleanVar(value=True)
            self.v_mt_replay = tk.BooleanVar(value=True)
            self.v_foreign_dlc = tk.BooleanVar(value=True)

            self.v_delivery = tk.StringVar(value='tar')
            self.v_status = tk.StringVar(value='Ready')
            self.v_detect = tk.StringVar(value='Scanning game folder...')

        def _build_ui(self):
            pad = {'padx': 10, 'pady': 4}
            style = ttk.Style(self)
            try:
                style.theme_use('clam')
            except tk.TclError:
                pass

            # Header
            hdr = ttk.Frame(self, padding=(12, 10, 12, 4))
            hdr.pack(fill='x')
            ttk.Label(hdr, text='Trails in the Sky 1st Chapter — Android Porter', font=('Segoe UI', 13, 'bold')).pack(anchor='w')
            ttk.Label(hdr, textvariable=self.v_detect, foreground='#2b5c8f').pack(anchor='w', pady=(2, 0))

            # Section 1: Files
            f_files = ttk.LabelFrame(self, text='1. Input & Output Files', padding=8)
            f_files.pack(fill='x', **pad)
            self._path_row(f_files, 0, 'Game Folder:', self.v_game_dir, self._browse_game_dir)
            self._path_row(f_files, 1, 'prod.keys:', self.v_keys, lambda: self._browse_file(self.v_keys, [('Switch Keys', '*.keys'), ('All Files', '*.*')]))
            self._path_row(f_files, 2, 'Vulkan Driver (.so / .zip):', self.v_driver, lambda: self._browse_file(self.v_driver, [('Vulkan Driver', '*.so *.zip'), ('All Files', '*.*')]))
            self._path_row(f_files, 3, 'Shared Font (.ttf, optional):', self.v_font, lambda: self._browse_file(self.v_font, [('TrueType Font', '*.ttf'), ('All Files', '*.*')]))
            self._path_row(f_files, 4, 'Output Folder:', self.v_out_dir, lambda: self._browse_dir(self.v_out_dir))
            f_files.columnconfigure(1, weight=1)

            # Section 2: Build Options
            f_opts = ttk.LabelFrame(self, text='2. Build Options', padding=8)
            f_opts.pack(fill='x', **pad)

            r0 = ttk.Frame(f_opts)
            r0.pack(fill='x', pady=(0, 6))
            ttk.Label(r0, text='Game Language:').pack(side='left')
            self.cb_lang = ttk.Combobox(r0, textvariable=self.v_lang, values=[x[0] for x in ALL_LANGUAGES], state='readonly', width=30)
            self.cb_lang.pack(side='left', padx=(6, 0))

            ttk.Checkbutton(f_opts, text='Compress RomFS with zstd (~8.7 GB instead of 14.3 GB)', variable=self.v_zstd).pack(anchor='w')
            ttk.Checkbutton(f_opts, text='Multithread Vulkan Replay (with PR #568 thermal fix)', variable=self.v_mt_replay).pack(anchor='w')
            ttk.Checkbutton(f_opts, text='Allow cross-region DLC (experimental — e.g., US DLC on Asia ROM)', variable=self.v_foreign_dlc).pack(anchor='w')

            ttk.Label(
                f_opts,
                text='Defaults: 900p, 60 FPS, 1x Detail Distance, Top HUD ON, 16x AF ON, Upscaling OFF, 16:9, Visual Mods OFF — all configurable in the pause menu.',
                foreground='#555555',
            ).pack(anchor='w', pady=(6, 0))

            # Section 3: Delivery Mode
            f_del = ttk.LabelFrame(self, text='3. Delivery Mode', padding=8)
            f_del.pack(fill='x', **pad)
            ttk.Radiobutton(
                f_del,
                text='Offline Bundle (.apk + single -data.tar) — Zero ADB: copy both files to phone Download/ and open the app',
                variable=self.v_delivery, value='tar',
            ).pack(anchor='w')
            ttk.Radiobutton(
                f_del,
                text='Direct ADB Install — push directly to a connected USB / Wireless ADB device',
                variable=self.v_delivery, value='adb',
            ).pack(anchor='w')

            # Action Bar & Progress
            act = ttk.Frame(self, padding=(10, 6))
            act.pack(fill='x')
            self.btn_check = ttk.Button(act, text='Check Setup', command=self._on_check)
            self.btn_check.pack(side='left', padx=(0, 6))
            self.btn_build = ttk.Button(act, text='Build Port', command=self._on_build)
            self.btn_build.pack(side='left', padx=(0, 6))
            self.btn_cancel = ttk.Button(act, text='Cancel', command=self._on_cancel, state='disabled')
            self.btn_cancel.pack(side='left', padx=(0, 6))
            ttk.Button(act, text='Open Output Folder', command=self._open_output).pack(side='right')

            prog = ttk.Frame(self, padding=(10, 0, 10, 4))
            prog.pack(fill='x')
            self.pbar = ttk.Progressbar(prog, mode='determinate', maximum=100)
            self.pbar.pack(fill='x')
            ttk.Label(prog, textvariable=self.v_status).pack(anchor='w', pady=(2, 0))

            # Log console
            f_log = ttk.LabelFrame(self, text='Build Log', padding=6)
            f_log.pack(fill='both', expand=True, padx=10, pady=(2, 10))
            self.txt = scrolledtext.ScrolledText(f_log, height=12, font=('Consolas', 9), state='disabled', wrap='word')
            self.txt.pack(fill='both', expand=True)

        def _path_row(self, parent, row, label, var, cmd):
            ttk.Label(parent, text=label).grid(row=row, column=0, sticky='w', padx=(0, 6), pady=2)
            ttk.Entry(parent, textvariable=var).grid(row=row, column=1, sticky='ew', pady=2)
            ttk.Button(parent, text='Browse...', command=cmd, width=10).grid(row=row, column=2, padx=(6, 0), pady=2)

        def _browse_game_dir(self):
            d = filedialog.askdirectory(initialdir=self.v_game_dir.get() or str(REPO_ROOT))
            if d:
                self.v_game_dir.set(d)
                self._refresh_scan()

        def _browse_dir(self, var):
            d = filedialog.askdirectory(initialdir=var.get() or str(REPO_ROOT))
            if d:
                var.set(d)

        def _browse_file(self, var, types):
            f = filedialog.askopenfilename(filetypes=types, initialdir=str(REPO_ROOT))
            if f:
                var.set(f)

        def _refresh_scan(self):
            gdir = Path(self.v_game_dir.get())
            info = scan_game_folder(gdir)
            if info['keys'] and not self.v_keys.get():
                self.v_keys.set(info['keys'])
            langs = languages_for_title(info['title_id'])
            labels = [x[0] for x in langs]
            self.cb_lang['values'] = labels
            if self.v_lang.get() not in labels:
                self.v_lang.set(labels[0])

            parts = [f'Region: {info["region"]}']
            if info['title_id']:
                parts.append(f'Title ID: {info["title_id"]}')
            parts.append('prod.keys: OK' if info['keys'] else 'prod.keys: Missing')
            if info['dlc_foreign']:
                parts.append(f'DLC: {info["dlc_foreign"]} cross-region detected')
            elif info['dlc_same']:
                parts.append(f'DLC: {info["dlc_same"]} found')
            parts.append(f'Engine: {self.engine_dir}')
            self.v_detect.set('  |  '.join(parts))

        def _log(self, msg: str):
            self.log_q.put(('log', msg))

        def _set_status(self, text: str, pct: float | None = None):
            self.log_q.put(('status', (text, pct)))

        def _drain_queue(self):
            try:
                while True:
                    kind, payload = self.log_q.get_nowait()
                    if kind == 'log':
                        self.txt.configure(state='normal')
                        self.txt.insert('end', payload + '\n')
                        self.txt.see('end')
                        self.txt.configure(state='disabled')
                        m = re.search(r'\[(\d+)/(\d+)\]\s+(.+)', payload)
                        if m:
                            k, n = int(m.group(1)), int(m.group(2))
                            pct = min(99.0, (k - 1) / max(1, n) * 100.0)
                            if payload.startswith('[') and '✓' in payload:
                                pct = min(100.0, k / max(1, n) * 100.0)
                            self.pbar['value'] = pct
                            self.v_status.set(f'Stage {k}/{n}: {m.group(3).strip()}')
                    elif kind == 'status':
                        text, pct = payload
                        self.v_status.set(text)
                        if pct is not None:
                            self.pbar['value'] = pct
                    elif kind == 'done':
                        ok, msg = payload
                        self._set_running(False)
                        self.v_status.set(msg)
                        if ok:
                            self.pbar['value'] = 100
                            messagebox.showinfo('Done', msg)
                        elif not self.cancel_req:
                            messagebox.showerror('Error', msg)
            except queue.Empty:
                pass
            self.after(100, self._drain_queue)

        def _set_running(self, running: bool):
            st = 'disabled' if running else 'normal'
            self.btn_build.configure(state=st)
            self.btn_check.configure(state=st)
            self.btn_cancel.configure(state='normal' if running else 'disabled')

        def _open_output(self):
            out = Path(self.v_out_dir.get() or str(DEFAULT_OUT_DIR))
            out.mkdir(parents=True, exist_ok=True)
            if os.name == 'nt':
                os.startfile(str(out))
            elif sys.platform == 'darwin':
                subprocess.Popen(['open', str(out)])
            else:
                subprocess.Popen(['xdg-open', str(out)])

        def _on_cancel(self):
            self.cancel_req = True
            if self.proc and self.proc.poll() is None:
                self._log('[cancel] Terminating active build process...')
                self.proc.terminate()

        def _on_check(self):
            self._set_running(True)
            self.cancel_req = False
            self._set_status('Checking environment and preparing engine...', 5)
            threading.Thread(target=self._worker_check, daemon=True).start()

        def _worker_check(self):
            try:
                py = prepare_engine(self.engine_dir, log=self._log, download_tools=True)
                run_step([str(py), '-m', 'porter', 'doctor'], cwd=self.engine_dir, log=self._log)
                self.log_q.put(('done', (True, 'Environment check complete! All required tools are ready.')))
            except Exception as e:
                self._log(f'[ERROR] {e}')
                self.log_q.put(('done', (False, f'Setup check failed: {e}')))

        def _on_build(self):
            gdir = Path(self.v_game_dir.get())
            keys = Path(self.v_keys.get())
            if not gdir.is_dir():
                messagebox.showerror('Missing Folder', f'Game folder does not exist:\n{gdir}')
                return
            if not keys.is_file():
                messagebox.showerror('Missing Keys', f'prod.keys file not found:\n{keys}')
                return
            self._set_running(True)
            self.cancel_req = False
            self._set_status('Preparing engine and starting build...', 2)
            threading.Thread(target=self._worker_build, daemon=True).start()

        def _worker_build(self):
            try:
                py = prepare_engine(self.engine_dir, log=self._log, download_tools=True)
                drv = resolve_vulkan_driver(self.v_driver.get().strip(), log=self._log) if self.v_driver.get().strip() else None
                font = Path(self.v_font.get().strip()).expanduser().resolve() if self.v_font.get().strip() else None
                out_dir = Path(self.v_out_dir.get().strip() or str(DEFAULT_OUT_DIR)).expanduser().resolve()
                out_dir.mkdir(parents=True, exist_ok=True)

                lang_code = LANG_CODE_MAP.get(self.v_lang.get(), '')

                cmd = build_porter_cmd(
                    py=py,
                    game_dir=Path(self.v_game_dir.get()).expanduser().resolve(),
                    keys_path=Path(self.v_keys.get()).expanduser().resolve(),
                    out_dir=out_dir,
                    language=lang_code,
                    driver_path=drv,
                    shared_font=font,
                    romfs_zstd=self.v_zstd.get(),
                    mt_replay=self.v_mt_replay.get(),
                    allow_foreign_dlc=self.v_foreign_dlc.get(),
                    delivery_mode=self.v_delivery.get(),
                    runtime_mods_dir=MODS_DIR if MODS_DIR.is_dir() else None,
                )
                self._log('$ ' + ' '.join(cmd))
                self.proc = subprocess.Popen(
                    cmd, cwd=str(self.engine_dir),
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                    text=True, encoding='utf-8', errors='replace', bufsize=1,
                )
                for line in self.proc.stdout:
                    self._log(line.rstrip('\n'))
                self.proc.wait()
                rc = self.proc.returncode
                self.proc = None
                if self.cancel_req:
                    self.log_q.put(('done', (False, 'Build cancelled by user.')))
                elif rc != 0:
                    self.log_q.put(('done', (False, f'Build failed with exit code {rc}. Check the log above.')))
                else:
                    if self.v_delivery.get() == 'tar':
                        msg = f'Build complete! Copy the .apk and -data.tar in:\n{out_dir}\nto your phone Download/ folder, install the APK, and open the game.'
                    else:
                        msg = 'Build and ADB installation complete!'
                    self.log_q.put(('done', (True, msg)))
            except Exception as e:
                self._log(f'[ERROR] {e}')
                self.log_q.put(('done', (False, f'Build error: {e}')))

    app = PorterApp()
    app.mainloop()


def main():
    ap = argparse.ArgumentParser(description='Trails in the Sky 1st Chapter Android Porter GUI')
    ap.add_argument('--check', action='store_true', help='Print environment/folder scan as JSON and exit (headless)')
    ap.add_argument('--game-dir', default=str(DEFAULT_GAME_DIR), help='Game folder for --check')
    ap.add_argument('--driver', default=None, help='Driver .so or .zip to test during --check')
    args = ap.parse_args()
    if args.check:
        sys.exit(run_check_cli(Path(args.game_dir), args.driver))
    launch_gui()


if __name__ == '__main__':
    main()
