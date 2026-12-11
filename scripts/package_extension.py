"""Package the same generated WebNav site as a Chromium new-tab extension."""
import json
import shutil
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
out = root / 'extension-dist'
if out.exists():
    shutil.rmtree(out)
shutil.copytree(root / 'dist', out)
shutil.copy2(root / 'extension/manifest.json', out / 'manifest.json')
for name in ('CNAME', '.nojekyll'):
    (out / name).unlink(missing_ok=True)
manifest = json.loads((out / 'manifest.json').read_text())
assert manifest['manifest_version'] == 3
assert (out / manifest['chrome_url_overrides']['newtab']).is_file()
archive = root / 'webnav-extension.zip'
with ZipFile(archive, 'w', ZIP_DEFLATED) as z:
    for path in sorted(out.rglob('*')):
        if path.is_file():
            z.write(path, path.relative_to(out))
with ZipFile(archive) as z:
    assert z.testzip() is None
    assert {'manifest.json', 'index.html', 'assets/js/atlas.js'} <= set(z.namelist())
print(f'Packaged WebNav {manifest["version"]}: {archive.name}')
