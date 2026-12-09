"""Read-only version check. No installation, telemetry or automatic overwrite."""
import json
import re
import urllib.request
import urllib.error
import subprocess
from pathlib import Path

def compare(local, remote):
    def parts(v):
        if not re.fullmatch(r'\d+\.\d+\.\d+', v):
            raise ValueError('Expected numeric major.minor.patch')
        return tuple(map(int, v.split('.')))
    return parts(remote) > parts(local)

def main():
    root = Path(__file__).resolve().parents[1]
    local = json.loads((root / 'version.json').read_text())
    try:
        req = urllib.request.Request('https://raw.githubusercontent.com/yqfcom/yuanqifeng-rednote-insights/main/yuanqifeng-rednote-insights/version.json', headers={'User-Agent': 'yuanqifeng-skill-version-check'})
        try:
            with urllib.request.urlopen(req, timeout=5) as response:
                remote = json.load(response)
        except urllib.error.URLError:
            remote = json.loads(subprocess.check_output(
                ["curl", "--fail", "--silent", "--max-time", "5", req.full_url], timeout=6
            ))
        newer = compare(local['version'], remote['version'])
        print(json.dumps({'status': 'update_available' if newer else 'current', 'local': local['version'], 'latest': remote['version'], 'repository': 'https://github.com/yqfcom/yuanqifeng-rednote-insights'}, ensure_ascii=False))
    except Exception as error:
        print(json.dumps({'status': 'unavailable', 'local': local['version'], 'reason': type(error).__name__}, ensure_ascii=False))

if __name__ == '__main__':
    main()
