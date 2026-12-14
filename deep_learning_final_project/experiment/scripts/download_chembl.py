"""Resume a partial ChEMBL download with bounded parallel HTTP range requests."""
import json
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from scaffold_pipeline import ROOT, URL, EXPECTED_SHA256, sha256_file


def main():
    target = ROOT / 'experiment/inputs/chembl_37_chemreps.txt.gz'
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists():
        assert sha256_file(target) == EXPECTED_SHA256
        print('Existing ChEMBL download verified', flush=True)
        return
    with urllib.request.urlopen(urllib.request.Request(URL, headers={'Range': 'bytes=0-0'}), timeout=120) as response:
        if response.status != 206 or not response.headers.get('Content-Range', '').startswith('bytes 0-0/'):
            raise RuntimeError('Server does not support precise range requests')
        total = int(response.headers['Content-Range'].split('/')[-1])
    prefix = target.with_suffix(target.suffix + '.part')
    offset = prefix.stat().st_size if prefix.exists() else 0
    staging = target.parent / 'download_ranges'
    staging.mkdir(exist_ok=True)
    manifest_path = staging / 'manifest.json'
    manifest = {'url': URL, 'size': total, 'prefix_bytes': offset, 'workers': 8}
    if manifest_path.exists():
        assert json.loads(manifest_path.read_text()) == manifest, 'Partial download layout changed'
    else:
        manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
    assert 0 <= offset <= total
    width = (total - offset + 7) // 8
    parts = [(i, offset + i * width, min(total - 1, offset + (i + 1) * width - 1))
             for i in range(8) if offset + i * width < total]

    def fetch(part):
        index, start, end = part
        path = staging / f'{index}.part'
        for attempt in range(4):
            have = path.stat().st_size if path.exists() else 0
            if have == end - start + 1:
                return path
            assert have < end - start + 1
            request = urllib.request.Request(URL, headers={'Range': f'bytes={start + have}-{end}'})
            try:
                with urllib.request.urlopen(request, timeout=120) as response:
                    expected = f'bytes {start + have}-{end}/{total}'
                    if response.status != 206 or response.headers.get('Content-Range') != expected:
                        raise RuntimeError('Server returned an unexpected byte range')
                    with path.open('ab') as out:
                        while block := response.read(1024 * 1024):
                            out.write(block)
                if path.stat().st_size != end - start + 1:
                    raise IOError('Incomplete range response')
                print(f'Range {index + 1}/{len(parts)} complete', flush=True)
                return path
            except (OSError, TimeoutError):
                if attempt == 3:
                    raise
                time.sleep(2)
        raise RuntimeError('Unreachable transfer state')

    print(f'Resuming {offset:,} of {total:,} bytes using 8 verified ranges', flush=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(fetch, part) for part in parts]
        while not all(f.done() for f in futures):
            import concurrent.futures
            concurrent.futures.wait(futures, timeout=30)
            have = offset + sum(p.stat().st_size for p in staging.glob('*.part'))
            print(f'Download: {have / 1e6:.1f}/{total / 1e6:.1f} MB', flush=True)
            for future in futures:
                if future.done():
                    future.result()
        paths = [f.result() for f in futures]
    assembled = target.with_suffix(target.suffix + '.assembled')
    with assembled.open('wb') as out:
        for path in ([prefix] if offset else []) + paths:
            with path.open('rb') as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b''):
                    out.write(block)
    assert assembled.stat().st_size == total
    assert sha256_file(assembled) == EXPECTED_SHA256, 'Official SHA256 mismatch'
    assembled.rename(target)
    print('Complete download matches official SHA256', flush=True)


if __name__ == '__main__':
    main()
