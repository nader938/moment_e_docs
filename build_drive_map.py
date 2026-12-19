#!/usr/bin/env python3
"""
build_drive_map.py — Generate an interactive HTML map of a Google Drive synced folder.

Reads Google Drive file IDs from macOS xattr metadata so every link opens
the exact file or folder in Drive — no search, no extra clicks.

Usage:
  python3 build_drive_map.py                       # auto-detect Drive folder
  python3 build_drive_map.py --path ~/path/to/folder
  python3 build_drive_map.py --open                # open in browser when done
  python3 build_drive_map.py --out ~/Desktop/map.html

Requires: Python 3.9+, macOS (uses xattr for Drive IDs)
"""

import os
import sys
import json
import sqlite3
import subprocess
import argparse
import webbrowser
from pathlib import Path
from datetime import datetime

# ── config ────────────────────────────────────────────────────────────────────

# Folders to skip entirely
SKIP_DIRS = {'.git', '__pycache__', '.DS_Store', 'node_modules', '.Trash'}

# File extensions → emoji icon
ICONS = {
    # docs
    '.pdf': '📄', '.doc': '📝', '.docx': '📝', '.gdoc': '📝',
    '.txt': '📃', '.md': '📃', '.rtf': '📃',
    # sheets
    '.xls': '📊', '.xlsx': '📊', '.gsheet': '📊', '.csv': '📊',
    # slides
    '.ppt': '🖼️', '.pptx': '🖼️', '.gslides': '🖼️', '.key': '🖼️',
    # images
    '.png': '🖼️', '.jpg': '🖼️', '.jpeg': '🖼️', '.gif': '🖼️',
    '.svg': '🖼️', '.webp': '🖼️', '.heic': '🖼️',
    # video
    '.mp4': '🎬', '.mov': '🎬', '.avi': '🎬', '.mkv': '🎬',
    '.m4v': '🎬', '.webm': '🎬',
    # audio
    '.mp3': '🎵', '.wav': '🎵', '.m4a': '🎵', '.aac': '🎵',
    # code / web
    '.html': '🌐', '.htm': '🌐', '.js': '💻', '.py': '💻',
    '.json': '💻', '.xml': '💻', '.css': '💻', '.sh': '💻',
    # archives
    '.zip': '📦', '.tar': '📦', '.gz': '📦', '.rar': '📦',
}

GDRIVE_ROOTS = [
    # Google Drive for Desktop (new)
    Path.home() / 'Library' / 'CloudStorage',
    # older Drive File Stream
    Path.home() / 'Google Drive',
    Path.home() / 'Google Drive File Stream',
]

# ── Drive ID helpers ──────────────────────────────────────────────────────────

# ── Drive ID lookup via Google DriveFS SQLite database ────────────────────────

_id_lookup: dict[str, str] = {}  # filename → drive_id (populated once)

def _load_drive_db() -> None:
    """Load filename→id mapping from Google Drive Desktop's local SQLite database."""
    driveFS = Path.home() / 'Library' / 'Application Support' / 'Google' / 'DriveFS'
    if not driveFS.exists():
        return
    for acct in driveFS.iterdir():
        if not acct.is_dir() or not acct.name.isdigit():
            continue
        for db_name in ('metadata_sqlite_db', 'mirror_metadata_sqlite.db'):
            db_path = acct / db_name
            if not db_path.exists():
                continue
            try:
                con = sqlite3.connect(f'file:{db_path}?mode=ro', uri=True, timeout=3)
                rows = con.execute(
                    'SELECT id, local_title FROM items '
                    'WHERE is_tombstone=0 AND trashed=0 AND local_title IS NOT NULL'
                ).fetchall()
                con.close()
                for fid, title in rows:
                    if title and fid and title not in _id_lookup:
                        _id_lookup[title] = fid
            except Exception:
                pass

def get_drive_id(path: str) -> str | None:
    """Return the Drive file ID for a local path using the DriveFS metadata DB."""
    if not _id_lookup:
        _load_drive_db()
    return _id_lookup.get(Path(path).name)


def drive_url(file_id: str, is_dir: bool) -> str:
    if is_dir:
        return f'https://drive.google.com/drive/folders/{file_id}'
    return f'https://drive.google.com/file/d/{file_id}/view'


# ── folder scanner ────────────────────────────────────────────────────────────

def fmt_size(n: int) -> str:
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024:
            return f'{n:.0f} {unit}'
        n /= 1024
    return f'{n:.1f} TB'


def scan(path: Path, depth: int = 0, max_depth: int = 6) -> dict:
    """Recursively scan a directory and collect metadata."""
    node = {
        'name': path.name,
        'path': str(path),
        'drive_id': get_drive_id(str(path)),
        'is_dir': True,
        'children_files': [],
        'children_dirs': [],
    }
    if depth >= max_depth:
        return node
    try:
        entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        for entry in entries:
            if entry.name in SKIP_DIRS or entry.name.startswith('.'):
                continue
            drive_id = get_drive_id(str(entry))
            if entry.is_dir():
                node['children_dirs'].append(scan(entry, depth + 1, max_depth))
            elif entry.is_file():
                try:
                    size = entry.stat().st_size
                except OSError:
                    size = 0
                ext = entry.suffix.lower()
                node['children_files'].append({
                    'name': entry.name,
                    'path': str(entry),
                    'drive_id': drive_id,
                    'is_dir': False,
                    'ext': ext,
                    'icon': ICONS.get(ext, '📎'),
                    'size': fmt_size(size),
                })
    except PermissionError:
        pass
    return node


# ── auto-detect Drive folder ──────────────────────────────────────────────────

TARGET_FOLDER = 'moment_e docs'

def find_drive_root(hint: str | None = None) -> Path:
    if hint:
        p = Path(hint).expanduser()
        if p.exists():
            return p
        sys.exit(f'Path not found: {hint}')

    # Search CloudStorage up to 3 levels deep for TARGET_FOLDER
    cs = Path.home() / 'Library' / 'CloudStorage'
    if cs.exists():
        for gdrive_dir in sorted(cs.iterdir()):
            if not gdrive_dir.name.lower().startswith('googledrive'):
                continue
            # Probe known Google Drive layout directly (os.walk fails on virtual Shared drives mounts)
            shared = gdrive_dir / 'Shared drives'
            my_drive = gdrive_dir / 'My Drive'
            candidates = (
                [my_drive / TARGET_FOLDER] +
                (list(shared.glob(f'*/{TARGET_FOLDER}')) if shared.exists() else []) +
                (list(my_drive.glob(f'*/{TARGET_FOLDER}')) if my_drive.exists() else [])
            )
            for c in candidates:
                if c.exists() and c.is_dir():
                    print(f'Found "{TARGET_FOLDER}" at: {c}')
                    return c

    sys.exit(
        f'Could not find "{TARGET_FOLDER}" folder automatically.\n'
        'Run with --path /path/to/folder'
    )


# ── HTML generation ───────────────────────────────────────────────────────────

def node_to_html(node: dict, level: int = 0) -> str:
    parts = []
    drive_id = node.get('drive_id')
    name = node['name']

    if node['is_dir']:
        folder_url = drive_url(drive_id, True) if drive_id else None
        link_attr = f'href="{folder_url}" target="_blank"' if folder_url else 'href="#"'
        id_badge = (f'<span class="id-badge" title="{drive_id}">{drive_id[:8]}…</span>'
                    if drive_id else '<span class="id-badge missing">no ID</span>')

        # subfolder block
        is_root = level == 0
        if is_root:
            parts.append(f'''
<div class="sf-block root-block">
  <div class="sf-head open" onclick="toggle(this)">
    <span class="sf-icon">📁</span>
    <a class="sf-name" {link_attr}>{name}</a>
    {id_badge}
    <span class="sf-count">{len(node["children_files"])} files · {len(node["children_dirs"])} folders</span>
    <span class="sf-arrow">▶</span>
  </div>
  <div class="sf-body">''')
        else:
            parts.append(f'''
<div class="sf-block" style="margin-left:{min(level*16,64)}px">
  <div class="sf-head" onclick="toggle(this)">
    <span class="sf-icon">📁</span>
    <a class="sf-name" {link_attr}>{name}</a>
    {id_badge}
    <span class="sf-count">{len(node["children_files"])} files · {len(node["children_dirs"])} folders</span>
    <span class="sf-arrow">▶</span>
  </div>
  <div class="sf-body collapsed">''')

        # files in this folder
        for f in node['children_files']:
            fid = f.get('drive_id')
            furl = drive_url(fid, False) if fid else None
            flink = f'href="{furl}" target="_blank"' if furl else 'href="#" onclick="return false"'
            fid_badge = (f'<span class="id-badge" title="{fid}">{fid[:8]}…</span>'
                         if fid else '<span class="id-badge missing">no ID</span>')
            parts.append(f'''    <a class="fr" {flink}>
      <span class="fi">{f["icon"]}</span>
      <span class="fb"><span class="fn">{f["name"]}</span></span>
      {fid_badge}
      <span class="fsize">{f["size"]}</span>
    </a>''')

        # subfolders
        for child in node['children_dirs']:
            parts.append(node_to_html(child, level + 1))

        parts.append('  </div>\n</div>')

    return '\n'.join(parts)


HTML_TEMPLATE = '''\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>moment·e — Drive Map</title>
<style>
  :root{{--blue:#1a5276;--lb:#2e86c1;--bg:#f0f3f7;--card:#fff;--bdr:#d5d8dc;--ink:#1c2833;--muted:#717d7e}}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:var(--bg);color:var(--ink);min-height:100vh}}
  header{{background:var(--blue);color:#fff;padding:1.1rem 1.5rem;display:flex;align-items:center;gap:1rem;position:sticky;top:0;z-index:10}}
  header h1{{font-size:1.1rem;font-weight:700}}
  header .meta{{font-size:.75rem;opacity:.65;margin-top:.1rem}}
  .hbtn{{display:inline-flex;align-items:center;gap:.35rem;padding:.35rem .8rem;background:rgba(255,255,255,.18);color:#fff;border-radius:5px;font-size:.78rem;font-weight:600;text-decoration:none;white-space:nowrap;margin-left:auto}}
  .hbtn:hover{{background:rgba(255,255,255,.28)}}
  .toolbar{{background:#fff;border-bottom:1px solid var(--bdr);padding:.6rem 1.5rem;display:flex;align-items:center;gap:.8rem;flex-wrap:wrap}}
  .toolbar input{{flex:1;min-width:200px;padding:.45rem .75rem;border:1px solid var(--bdr);border-radius:6px;font-size:.85rem;outline:none}}
  .toolbar input:focus{{border-color:var(--lb)}}
  .toolbar label{{font-size:.8rem;color:var(--muted);display:flex;align-items:center;gap:.35rem;cursor:pointer}}
  .stats{{font-size:.78rem;color:var(--muted);margin-left:auto}}
  .content{{padding:1.5rem;max-width:1100px;margin:0 auto}}

  /* folder blocks */
  .sf-block{{margin-bottom:.8rem;border:1px solid var(--bdr);border-radius:10px;overflow:hidden;background:#fff}}
  .root-block{{border-color:#b3cde0;border-width:2px}}
  .sf-head{{display:flex;align-items:center;gap:.6rem;padding:.6rem 1rem;background:#f8fafc;border-bottom:1px solid var(--bdr);cursor:pointer;font-size:.85rem;font-weight:700;user-select:none}}
  .sf-head:hover{{background:#eef3f8}}
  .sf-icon{{font-size:1rem;min-width:1.3rem;text-align:center}}
  .sf-name{{color:var(--blue);text-decoration:none;font-weight:700}}
  .sf-name:hover{{text-decoration:underline}}
  .sf-count{{font-size:.7rem;color:var(--muted);font-weight:400;margin-left:.2rem}}
  .sf-arrow{{margin-left:auto;font-size:.75rem;color:var(--muted);transition:transform .18s;flex-shrink:0}}
  .sf-head.open .sf-arrow{{transform:rotate(90deg)}}
  .sf-body{{padding:.6rem .8rem}}
  .sf-body.collapsed{{display:none}}

  /* file rows */
  .fr{{display:flex;align-items:center;gap:.55rem;padding:.38rem .6rem;background:#fff;border:1px solid var(--bdr);border-radius:6px;margin-bottom:.28rem;font-size:.82rem;text-decoration:none;color:var(--ink)}}
  .fr:hover{{border-color:var(--lb);background:#f4f9ff}}
  .fi{{font-size:.9rem;min-width:1.2rem;text-align:center;flex-shrink:0}}
  .fb{{flex:1;min-width:0}}
  .fn{{font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;display:block}}
  .fsize{{font-size:.7rem;color:var(--muted);flex-shrink:0}}

  /* ID badges */
  .id-badge{{font-size:.62rem;padding:.08rem .4rem;border-radius:12px;background:#eaf0f6;color:#2e6da4;font-family:monospace;white-space:nowrap;flex-shrink:0;cursor:help}}
  .id-badge.missing{{background:#fdf3ec;color:#c0392b}}

  /* search hide */
  .fr.hidden{{display:none}}
  .sf-block.hidden{{display:none}}
  .sf-block.search-active .sf-body{{display:block!important}}

  .ts{{font-size:.72rem;color:var(--muted);padding:.4rem 1rem .2rem}}
</style>
</head>
<body>
<header>
  <div>
    <h1>moment·e · Drive Map</h1>
    <div class="meta">CUTA Lab · SDSU · namir@sdsu.edu — INTERNAL USE ONLY · generated {ts}</div>
  </div>
  <a class="hbtn" href="https://nader938.github.io/moment_e_docs/" target="_blank">🌐 Live Site ↗</a>
  <a class="hbtn" href="https://drive.google.com/drive/folders/{root_id}" target="_blank" style="margin-left:.4rem">📁 Open Root ↗</a>
</header>
<div class="toolbar">
  <input type="search" id="q" placeholder="Filter files and folders…" oninput="filter(this.value)">
  <label><input type="checkbox" id="show-ids" onchange="toggleIds(this.checked)"> Show IDs</label>
  <span class="stats" id="stats">{file_count} files · {dir_count} folders</span>
</div>
<div class="content">
{body}
</div>
<script>
  function toggle(head){{
    head.classList.toggle('open');
    head.nextElementSibling.classList.toggle('collapsed');
  }}
  function toggleIds(show){{
    document.querySelectorAll('.id-badge').forEach(el=>el.style.display=show?'':'none');
  }}
  document.addEventListener('DOMContentLoaded',()=>toggleIds(false));

  function filter(q){{
    q = q.toLowerCase().trim();
    document.querySelectorAll('.sf-block').forEach(block=>{{
      block.classList.remove('search-active','hidden');
      let anyVisible = false;
      block.querySelectorAll('.fr').forEach(row=>{{
        const name = (row.querySelector('.fn')?.textContent||'').toLowerCase();
        const match = !q || name.includes(q);
        row.classList.toggle('hidden', !match);
        if(match) anyVisible = true;
      }});
      const folderName = (block.querySelector('.sf-name')?.textContent||'').toLowerCase();
      if(q && folderName.includes(q)) anyVisible = true;
      if(q){{
        block.classList.toggle('hidden', !anyVisible);
        if(anyVisible) block.classList.add('search-active');
      }}
    }});
  }}
</script>
</body>
</html>
'''


# ── count helpers ─────────────────────────────────────────────────────────────

def count_nodes(node: dict) -> tuple[int, int]:
    files = len(node['children_files'])
    dirs = len(node['children_dirs'])
    for child in node['children_dirs']:
        f, d = count_nodes(child)
        files += f
        dirs += d
    return files, dirs


# ── main ──────────────────────────────────────────────────────────────────────

def main():
    p = argparse.ArgumentParser(description='Build a Drive Map HTML from a synced folder.')
    p.add_argument('--path', help='Path to the Google Drive synced folder')
    p.add_argument('--out', default='drive-map.html', help='Output HTML file (default: drive-map.html)')
    p.add_argument('--open', action='store_true', help='Open in browser when done')
    p.add_argument('--max-depth', type=int, default=6, help='Max folder depth to scan (default: 6)')
    args = p.parse_args()

    root_path = find_drive_root(args.path)
    print(f'Scanning: {root_path}')
    print('Reading Drive IDs from xattr metadata…')

    tree = scan(root_path, max_depth=args.max_depth)
    file_count, dir_count = count_nodes(tree)
    root_id = tree.get('drive_id') or ''
    root_url = drive_url(root_id, True) if root_id else '#'

    print(f'Found {file_count} files in {dir_count} folders')

    # Quick ID check — sample first 5 files
    print('\n--- Drive ID check (first 5 files) ---')
    sample_count = [0]
    def _sample(node):
        if sample_count[0] >= 5: return
        for f in node['children_files']:
            if sample_count[0] >= 5: break
            print(f'  {f["name"]!r:40s}  id={f["drive_id"] or "NONE"}')
            sample_count[0] += 1
        for d in node['children_dirs']:
            _sample(d)
    _sample(tree)
    print('--- end check ---\n')

    print('Generating HTML…')

    body = node_to_html(tree, level=0)
    ts = datetime.now().strftime('%Y-%m-%d %H:%M')

    html = HTML_TEMPLATE.format(
        ts=ts,
        root_id=root_id,
        file_count=file_count,
        dir_count=dir_count,
        body=body,
    )

    out = Path(args.out).expanduser()
    out.write_text(html, encoding='utf-8')
    print(f'Written: {out}  ({out.stat().st_size // 1024} KB)')

    if args.open:
        webbrowser.open(out.resolve().as_uri())
        print('Opened in browser.')


if __name__ == '__main__':
    main()
