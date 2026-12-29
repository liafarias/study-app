from pathlib import Path

root = Path(SPECPATH)
assets = root / 'assets'
datas = [(str(path), str(Path('assets') / path.relative_to(assets).parent))
         for path in assets.rglob('*') if path.is_file() and path.suffix.lower() in {'.png', '.svg', '.ttf', '.wav', '.ico'}]
a = Analysis([str(root / 'src/main.py')], pathex=[str(root / 'src')], datas=datas,
             hiddenimports=[], excludes=['PySide6.QtWebEngineCore', 'PySide6.QtWebEngineWidgets', 'PySide6.QtPdf'])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='StudyApp', console=False,
          icon=str(assets / 'icons/app-icon.png'))
coll = COLLECT(exe, a.binaries, a.datas, name='StudyApp')
