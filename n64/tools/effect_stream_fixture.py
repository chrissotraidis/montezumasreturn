#!/usr/bin/env python3
"""Re-encode normalized private PCM with Huffman packing for paired RSP tests."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import subprocess


def sha(data):
    return hashlib.sha256(data).hexdigest()


def prepare(assets, filesystem, output, converter, cache_root):
    report = json.loads((assets / 'effects.json').read_text())
    reference = filesystem / 'reference'
    reference.mkdir(exist_ok=False)
    rows = []
    for index, sample in enumerate(report['samples']):
        if sample['midi']:
            continue
        config = sample['config']
        if config.get('vadpcm_huffman') is not False:
            raise ValueError('production PCM must explicitly disable Huffman packing')
        if config['converter'] != sha(converter.read_bytes()):
            raise ValueError('reference encoder differs from production encoder')
        key = sha(json.dumps(config, sort_keys=True).encode())
        source = cache_root / key / 'effect.wav'
        directory = output / f's{index:03d}'
        directory.mkdir()
        with (directory / 'compress.log').open('w') as log:
            subprocess.run([str(converter), '--wav-mono', '--wav-resample', str(config['rate']),
                            '--wav-compress', 'vadpcm,huffman=true', '--wav-loop', 'false',
                            '-o', str(directory), str(source)], stdout=log, stderr=log, check=True)
        old = (directory / 'effect.wav64').read_bytes()
        new = (filesystem / 'effects' / f's{index:03d}.wav64').read_bytes()
        if sha(new) != sample['wav64_sha256']:
            raise ValueError('staged production sample hash mismatch')
        # Main PCM fields and predictor codebooks must match before runtime proof.
        if old[:24] != new[:24] or old[:5] != b'WV64\x0a':
            raise ValueError('waveform header mismatch')
        if struct.unpack_from('>H', old, 34)[0] != 1 or struct.unpack_from('>H', new, 34)[0] != 0:
            raise ValueError('expected Huffman/plain VADPCM pair')
        predictors, order = old[32:34]
        book_bytes = predictors * order * 16 + 8
        if old[32:34] != new[32:34] or old[128:128+book_bytes] != new[128:128+book_bytes]:
            raise ValueError('predictor codebook mismatch')
        shutil.copyfile(directory / 'effect.wav64', reference / f's{index:03d}.wav64')
        rows.append(dict(index=index, name=sample['name'], source_sha256=sample['input_sha256'],
                         huffman_sha256=sha(old), plain_sha256=sha(new)))
    if not 0 < len(rows) <= 1024:
        raise ValueError('invalid fixture count')
    (filesystem / 'pairs.bin').write_bytes(struct.pack('>8sHH', b'MR64EQ01', len(rows), 0) +
        b''.join(struct.pack('>H', row['index']) for row in rows))
    return dict(samples=rows, count=len(rows), cases=4*len(rows))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('assets', 'filesystem', 'output', 'converter', 'cache'):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(prepare(args.assets, args.filesystem, args.output,
                             args.converter, args.cache), indent=2))
