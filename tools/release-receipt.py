import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'site'
RECEIPT = ROOT / 'release-receipt.json'


def sha256(stream):
    return hashlib.file_digest(stream, 'sha256').hexdigest()


def file_sha(path):
    with path.open('rb') as stream:
        return sha256(stream)


def zip_hashes(archive):
    hashes = {}
    with ZipFile(archive) as bundle:
        for item in bundle.infolist():
            if item.is_dir():
                continue
            name = item.filename
            if name.startswith('/') or '..' in name.split('/') or '\\' in name or name in hashes:
                raise ValueError(f'Invalid or duplicate ZIP entry: {name}')
            with bundle.open(item) as stream:
                hashes[name] = sha256(stream)
    return hashes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=('record', 'verify'))
    parser.add_argument('archive', type=Path, nargs='?')
    args = parser.parse_args()
    try:
        files = {path.relative_to(SITE).as_posix(): file_sha(path)
                 for path in sorted(SITE.rglob('*')) if path.is_file()}
        if 'index.html' not in files:
            raise ValueError('site/index.html is missing')
        if args.command == 'record':
            if args.archive is None:
                parser.error('record requires the original ZIP')
            digest = file_sha(args.archive)
            if files != zip_hashes(args.archive) or digest != file_sha(args.archive):
                raise ValueError('site/ does not exactly match the ZIP, or the ZIP changed')
            RECEIPT.write_text(json.dumps({'archive': args.archive.name, 'sha256': digest, 'files': files},
                                          ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        else:
            receipt = json.loads(RECEIPT.read_text(encoding='utf-8'))
            digest = receipt['sha256']
            if files != receipt['files']:
                raise ValueError('site/ differs from the recorded release')
            if args.archive is not None and (digest != file_sha(args.archive) or files != zip_hashes(args.archive)):
                raise ValueError('ZIP differs from the recorded release')
        print(f'SHA-256: {digest}')
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
