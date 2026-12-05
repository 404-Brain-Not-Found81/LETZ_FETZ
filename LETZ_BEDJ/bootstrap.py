"""Install dependencies into the system Python, then launch."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CHECK = 'import numpy, mutagen; from mutagen.id3 import ID3; assert (1, 47) <= mutagen.version[:2] < (2, 0); assert (1, 26) <= tuple(map(int, numpy.__version__.split(".")[:2])) < (3, 0)'

def main():
    if sys.version_info < (3, 10):
        raise SystemExit('Python 3.10 oder neuer erforderlich.')
    if sys.prefix != sys.base_prefix:
        raise SystemExit('Bitte die systemweit installierte Python-Version verwenden, keine virtuelle Umgebung.')
    executable = sys.executable
    check = subprocess.run([executable, '-c', CHECK], capture_output=True)
    if check.returncode:
        if subprocess.run([executable, '-m', 'pip', '--version'], capture_output=True).returncode:
            subprocess.check_call([executable, '-m', 'ensurepip', '--upgrade'])
        print('Installiere benötigte Bibliotheken in die System-Python-Installation …', flush=True)
        subprocess.check_call([executable, '-m', 'pip', '--isolated', 'install', '--no-user', '-r', str(ROOT / 'requirements.txt')])
        subprocess.check_call([executable, '-c', CHECK])
    return subprocess.call([executable, '-B', str(ROOT / 'app.py'), *sys.argv[1:]], cwd=ROOT)

if __name__ == '__main__':
    raise SystemExit(main())
