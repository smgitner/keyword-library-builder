"""Build a skill ZIP from public package files; exclude Git metadata and outputs."""
import argparse
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED


def package(destination):
    root = Path(__file__).resolve().parents[1]
    files = ['SKILL.md', 'README.md', '.gitignore']
    for folder in ['agents', 'references', 'scripts', 'examples', 'tests', 'docs']:
        for file in (root / folder).rglob('*'):
            if file.is_file() and '__pycache__' not in file.parts and file.suffix != '.pyc':
                files.append(str(file.relative_to(root)))
    destination = Path(destination).resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(destination, 'w', ZIP_DEFLATED) as bundle:
        for name in sorted(files):
            bundle.write(root / name, Path('keyword-library-builder') / name)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', help='Destination ZIP path')
    print(package(parser.parse_args().output))
