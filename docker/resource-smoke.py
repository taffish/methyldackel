"""Offline representative resource contract; no production database download."""
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

fixture=Path('/opt/methyldackel/share/testdata/synthetic.bw')
sha=hashlib.sha256(fixture.read_bytes()).hexdigest()
def run(*args,ok=True):
    p=subprocess.run(['methyldackel-resources',*map(str,args)],capture_output=True,text=True,timeout=30)
    assert (p.returncode==0)==ok,(args,p.returncode,p.stderr)
    return p
with tempfile.TemporaryDirectory(prefix='methyldackel-resource-') as tmp:
    root=Path(tmp);target=root/'local-smoke'
    args=['install','--resource','local-smoke','--resource-root',root,'--source',fixture,
          '--sha256',sha,'--assembly','synthetic-chrCG','--kmer','100','--license-note','CC0 synthetic test fixture']
    run('--help');assert 'hg38-k100-20170503' in run('list').stdout
    run(*args,'--dry-run');assert not target.exists()
    run('install','--resource','hg38-k100-20170503','--resource-root',root,ok=False)
    run(*args);run('verify',target)
    before={p.name:(p.stat().st_ino,p.stat().st_mtime_ns,p.read_bytes()) for p in target.iterdir()}
    assert 'already installed' in run(*args).stdout
    assert before=={p.name:(p.stat().st_ino,p.stat().st_mtime_ns,p.read_bytes()) for p in target.iterdir()}
    original=(target/'mappability.bw').read_bytes()
    (target/'mappability.bw').write_bytes(original[:-1])
    run('verify',target,ok=False);run(*args,ok=False)
    assert (target/'mappability.bw').read_bytes()==original[:-1]
    (target/'mappability.bw').write_bytes(original);run('verify',target)
    sentinel=root/'outside';sentinel.write_text('keep')
    (target/'extra').symlink_to(sentinel)
    run('verify',target,ok=False);run(*args,ok=False)
    assert sentinel.read_text()=='keep';(target/'extra').unlink()
    run('verify',target)
print('PASS explicit local install / full identity / idempotency / corrupt and symlink rejection / recovery')
