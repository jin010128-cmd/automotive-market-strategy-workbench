"""Initialize a local workspace from the versioned public sample without overwriting work."""
from pathlib import Path
from shutil import copy2
P = Path(__file__).resolve().parent

def initialize():
    data, exports = P / 'data', P / 'deliverables'
    for directory in (data, exports, P / 'results'):
        directory.mkdir(exist_ok=True)
    for source in (P / 'examples' / 'data').glob('*'):
        target = data / source.name
        if not target.exists():
            copy2(source, target)
    for source in (P / 'examples').glob('*'):
        if source.is_file() and not (exports / source.name).exists():
            copy2(source, exports / source.name)

if __name__ == '__main__':
    initialize()
    print('示例工作区已初始化（未覆盖已有文件）。')
