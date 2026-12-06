"""One immutable Bismap member per root; same validator on host and in image."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys

SCHEMA = "taffish.methyldackel.resource.v1"
# Public hosts can move or replace tracks. Keep this ID tied to these exact bytes;
# restore a verified local copy, or review source/terms and use a new catalog ID.
# A fresh checksum alone is not evidence of identity or redistribution permission.
CATALOG = {
    "hg38-k100-20170503": {
        "assembly": "hg38", "kmer": 100, "format": "bigWig",
        "bytes": 1111797362,
        "sha256": "8db66fa89f47f019bd4a011889cc6891aff2f55a661a831c4182651f140b0074",
        "url": "https://hgdownload.soe.ucsc.edu/gbdb/hg38/hoffmanMappability/k100.Bismap.MultiTrackMappability.bw",
        "license": "Bismap data terms must be reviewed separately; not redistributed in this image. See https://bismap.hoffmanlab.org/ and https://zenodo.org/records/800645 (GPL version statements differ).",
    }
}
SAFE_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,100}\Z")

def identity(s):
    return s.st_dev, s.st_ino, stat.S_IFMT(s.st_mode)

def unchanged(s):
    return identity(s), s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink

def inventory(fd):
    # Use a new directory stream after writes. Some tmpfs/kernel combinations
    # retain an empty first scan on a descriptor opened before file creation.
    # The pinned inode remains authoritative; this is not a retry/ignore policy.
    scan = os.open('.', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
    try:
        if identity(os.fstat(scan)) != identity(os.fstat(fd)):
            raise ValueError('resource directory identity changed')
        return set(os.listdir(scan))
    finally:
        os.close(scan)

class Directory:
    """Pin every component, reject links, and detect parent/name replacement."""
    def __init__(self, path):
        self.path = Path(os.path.abspath(path))
        self.nodes = []
        self.fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
        try:
            for name in self.path.parts[1:]:
                parent = self.fd
                child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                self.nodes.append((parent, name, identity(os.fstat(child))))
                self.fd = child
        except BaseException:
            self.close()
            raise

    def check(self):
        for parent, name, ident in self.nodes:
            if identity(os.stat(name, dir_fd=parent, follow_symlinks=False)) != ident:
                raise ValueError("resource parent/name changed; retain recovery data")

    def close(self):
        for fd in {self.fd} | {x[0] for x in self.nodes}:
            os.close(fd)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

@contextlib.contextmanager
def regular(parent, name, flags=os.O_RDONLY, mode=0o600):
    fd = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, mode, dir_fd=parent)
    try:
        s = os.fstat(fd)
        if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1:
            raise ValueError("resource must be a regular, non-hardlinked file: " + name)
        yield fd
    finally:
        os.close(fd)

def digest_fd(fd):
    before = os.fstat(fd)
    os.lseek(fd, 0, os.SEEK_SET)
    h = hashlib.sha256()
    while True:
        block = os.read(fd, 1024 * 1024)
        if not block:
            break
        h.update(block)
    if unchanged(before) != unchanged(os.fstat(fd)):
        raise ValueError("resource changed while reading")
    return h.hexdigest()

def bigwig(fd):
    size = os.fstat(fd).st_size
    data = os.pread(fd, 64, 0)
    if len(data) != 64:
        raise ValueError("truncated bigWig")
    order = '<' if data[:4] == b'\x26\xfc\x8f\x88' else '>'
    magic, version, zooms, chrom, values, index = struct.unpack(order+'IHHQQQ', data[:32])
    if magic != 0x888FFC26 or version != 4 or not (64 <= chrom < values < index < size):
        raise ValueError("invalid bigWig envelope/offsets")
    if os.pread(fd, 4, size-4) != data[:4]:
        raise ValueError("incomplete bigWig trailer")

def strict_json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError("duplicate JSON key: " + key)
            result[key] = value
        return result
    return json.loads(data, object_pairs_hook=pairs)

def validate_source(resource, source):
    if not isinstance(resource, str) or not SAFE_ID.fullmatch(resource) or not isinstance(source, dict):
        raise ValueError("invalid resource identity")
    if resource in CATALOG:
        if source != CATALOG[resource]:
            raise ValueError("resource differs from fixed official catalog")
    elif resource.startswith('local-'):
        if (set(source) != {'assembly','kmer','format','bytes','sha256','url','license'}
                or source.get('format') != 'bigWig' or source.get('url') != 'user-authorized-local-file'
                or not isinstance(source.get('assembly'),str) or not SAFE_ID.fullmatch(source['assembly'])
                or type(source.get('kmer')) is not int or not 1 <= source['kmer'] <= 10000
                or not isinstance(source.get('license'),str) or not source['license'].strip()):
            raise ValueError("invalid local resource provenance")
    else:
        raise ValueError("unknown resource ID; custom imports must use local-*")
    if (type(source.get('bytes')) is not int or source['bytes'] < 68
            or not isinstance(source.get('sha256'),str) or not re.fullmatch(r'[a-f0-9]{64}',source['sha256'])):
        raise ValueError("invalid resource size/checksum")

def verify_fd(fd, expected_id=None):
    before = inventory(fd)
    if before != {'resource.json','mappability.bw'}:
        raise ValueError("resource must contain exactly resource.json and mappability.bw")
    with regular(fd,'resource.json') as meta:
        if os.fstat(meta).st_size > 16384:
            raise ValueError("resource receipt too large")
        metadata_state = os.fstat(meta)
        metadata_bytes = os.read(meta,16385)
        receipt = strict_json(metadata_bytes)
    if not isinstance(receipt,dict) or set(receipt) != {'schema','resource','source'} or receipt['schema'] != SCHEMA:
        raise ValueError("unsupported resource receipt")
    resource, source = receipt['resource'], receipt['source']
    validate_source(resource, source)
    if expected_id and expected_id != resource:
        raise ValueError("selected resource ID mismatch")
    with regular(fd,'mappability.bw') as payload:
        state = os.fstat(payload)
        if state.st_size != source['bytes'] or digest_fd(payload) != source['sha256']:
            raise ValueError("resource payload checksum/size mismatch")
        bigwig(payload)
        if (unchanged(os.fstat(payload)) != unchanged(state)
                or identity(os.stat('mappability.bw',dir_fd=fd,follow_symlinks=False)) != identity(state)):
            raise ValueError("resource payload replaced")
    with regular(fd,'resource.json') as meta:
        if unchanged(os.fstat(meta)) != unchanged(metadata_state) or os.read(meta,16385) != metadata_bytes:
            raise ValueError("resource receipt changed")
    if inventory(fd) != before:
        raise ValueError("resource inventory changed")
    return receipt

def verify(root, expected_id=None):
    with Directory(root) as directory:
        receipt = verify_fd(directory.fd, expected_id)
        directory.check()
        return receipt

if __name__ == '__main__':
    try:
        verify(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
    except (ValueError,OSError,KeyError,TypeError) as exc:
        print('methyldackel-resources: '+str(exc),file=sys.stderr)
        sys.exit(1)
