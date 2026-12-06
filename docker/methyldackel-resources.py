#!/usr/bin/env python3
"""Explicit, immutable single-member installation; no scientific parameter selection."""
import argparse
from contextlib import contextmanager
import ctypes
import fcntl
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import uuid

sys.path.insert(0, '/opt/methyldackel/lib')
from resource_validation import (CATALOG, SCHEMA, SAFE_ID, Directory, regular, identity, inventory,
                                 digest_fd, bigwig, strict_json, validate_source, verify, verify_fd)

CATCH = {signal.SIGINT, signal.SIGTERM, signal.SIGHUP}
@contextmanager
def deferred():
    old = signal.pthread_sigmask(signal.SIG_BLOCK, CATCH)
    try:
        yield
    finally:
        signal.pthread_sigmask(signal.SIG_SETMASK, old)

def write_new(parent, name, data, mode=0o600):
    with regular(parent,name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,mode) as fd:
        with os.fdopen(os.dup(fd),'wb') as stream:
            stream.write(data); stream.flush(); os.fsync(stream.fileno())

def download(fd, item):
    cmd=['curl','--fail','--location','--proto','=https','--proto-redir','=https',
         '--retry','3','--retry-all-errors','--retry-max-time','1800','--connect-timeout','20',
         '--max-time','900','--continue-at','-','--output',f'/proc/self/fd/{fd}',item['url']]
    process=None
    try:
        with deferred():
            process=subprocess.Popen(cmd,pass_fds=(fd,),start_new_session=True)
        rc=process.wait(timeout=2000)
        if rc:
            raise ValueError('download failed; verified-ID partial retained; retry the same command')
    finally:
        if process is not None and process.poll() is None:
            os.killpg(process.pid,signal.SIGTERM)
            try: process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid,signal.SIGKILL);process.wait(timeout=5)

def promote(parent, cache, stage, target):
    rename=ctypes.CDLL(None,use_errno=True).renameat2
    rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint]
    rename.restype=ctypes.c_int
    if rename(cache,os.fsencode(stage),parent,os.fsencode(target),1):
        n=ctypes.get_errno();raise OSError(n,os.strerror(n),target)

def install(args):
    resource=args.resource
    if not SAFE_ID.fullmatch(resource):
        raise ValueError('choose a safe explicit --resource ID; see list')
    item=CATALOG.get(resource)
    if item is None:
        if not args.source or not args.sha256 or not args.assembly or not args.kmer or not args.license_note:
            raise ValueError('local-* requires --source --sha256 --assembly --kmer --license-note')
        with Directory(Path(os.path.abspath(args.source)).parent) as sd:
            with regular(sd.fd,Path(args.source).name) as sf:
                item=dict(assembly=args.assembly,kmer=args.kmer,format='bigWig',bytes=os.fstat(sf).st_size,
                          sha256=args.sha256,url='user-authorized-local-file',license=args.license_note)
    validate_source(resource,item)
    if resource in CATALOG and any([args.sha256,args.assembly,args.kmer,args.license_note]):
        raise ValueError('fixed resource metadata cannot be overridden')
    root=Path(os.path.abspath(args.resource_root));target=root/resource
    receipt=dict(schema=SCHEMA,resource=resource,source=item)
    plan=dict(resource=resource,target=str(target),source=item,required_free_bytes=2*item['bytes']+16777216,
              network='none' if args.source else 'requires --allow-network and --accept-resource-terms',
              existing='full validation; never overwritten',cache=str(root/('.'+resource+'.download')))
    if args.dry_run:
        print(json.dumps(plan,indent=2));return
    # Parent must be prepared explicitly. No recursive mkdir or implicit privileged writes.
    with Directory(root) as parent:
        if resource in inventory(parent.fd):
            got=verify(target,resource)
            if got != receipt:
                raise ValueError('existing resource identity differs; choose a new immutable ID')
            print('already installed; fully verified; no writes or network');return
        if not args.source and not (args.allow_network and args.accept_resource_terms):
            raise ValueError('missing local --source; network requires --allow-network --accept-resource-terms')
        free=os.fstatvfs(parent.fd)
        if free.f_bavail*free.f_frsize < plan['required_free_bytes']:
            raise ValueError('insufficient free space; see --dry-run')
        cache_name='.'+resource+'.download'
        with deferred():
            try:os.mkdir(cache_name,0o700,dir_fd=parent.fd)
            except FileExistsError:pass
        with Directory(root/cache_name) as cache:
            cs=os.fstat(cache.fd)
            if cs.st_uid != os.getuid() or stat.S_IMODE(cs.st_mode) != 0o700:
                raise ValueError('cache must be an owned physical 0700 directory')
            with regular(cache.fd,'lock',os.O_RDWR|os.O_CREAT) as lock:
                if os.fstat(lock).st_uid != os.getuid():
                    raise ValueError('foreign cache lock')
                try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
                except BlockingIOError:raise ValueError('resource installation is already running') from None
                # The persistent lock inode avoids stale locks and wait-on-unlinked-lock races.
                metadata=json.dumps(receipt,sort_keys=True).encode()
                if 'identity.json' not in inventory(cache.fd):
                    if inventory(cache.fd) != {'lock'}:
                        raise ValueError('cache identity missing; retain existing recovery data')
                    with deferred():write_new(cache.fd,'identity.json',metadata)
                with regular(cache.fd,'identity.json') as meta:
                    if os.fstat(meta).st_size > 16384 or strict_json(os.read(meta,16385)) != receipt:
                        raise ValueError('cache resource identity mismatch; nothing removed')
                if args.source:
                    source=Path(os.path.abspath(args.source))
                    with Directory(source.parent) as sd:
                        with regular(sd.fd,source.name) as sf:
                            stage_install(parent,cache,target.name,sf,item,receipt)
                        sd.check()
                else:
                    with regular(cache.fd,'source.part',os.O_RDWR|os.O_CREAT) as sf:
                        if os.fstat(sf).st_uid != os.getuid():raise ValueError('foreign download cache')
                        size=os.fstat(sf).st_size
                        if size > item['bytes']:raise ValueError('oversized cache retained; no overwrite')
                        if size < item['bytes']:download(sf,item)
                        stage_install(parent,cache,target.name,sf,item,receipt)
                cache.check();parent.check()
    print('installed '+resource+'; analysis must bind '+str(target)+' read-only')

def stage_install(parent,cache,target,sf,item,receipt):
    source_before=os.fstat(sf)
    if source_before.st_size != item['bytes'] or digest_fd(sf) != item['sha256']:
        raise ValueError('source checksum/size mismatch; source/cache retained, nothing promoted')
    bigwig(sf)
    name='stage-'+uuid.uuid4().hex
    fd=None;created=[];ident=None;promoted=False
    try:
        with deferred():
            os.mkdir(name,0o700,dir_fd=cache.fd)
            fd=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=cache.fd)
            ident=identity(os.fstat(fd))
        for filename in ['mappability.bw','resource.json']:
            with deferred():
                out=os.open(filename,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
                created.append((filename,identity(os.fstat(out))))
            with os.fdopen(out,'wb') as stream:
                if filename=='mappability.bw':
                    os.lseek(sf,0,os.SEEK_SET)
                    while True:
                        block=os.read(sf,1024*1024)
                        if not block:break
                        stream.write(block)
                else:stream.write((json.dumps(receipt,sort_keys=True,indent=2)+'\n').encode())
                stream.flush();os.fsync(stream.fileno());os.fchmod(stream.fileno(),0o644)
        os.fchmod(fd,0o755)
        verify_fd(fd,receipt['resource'])
        parent.check();cache.check()
        if identity(os.stat(name,dir_fd=cache.fd,follow_symlinks=False)) != ident:
            raise ValueError('stage replaced; refusing promotion')
        with deferred():
            promote(parent.fd,cache.fd,name,target)
            promoted=True
            os.fsync(parent.fd)
    finally:
        with deferred():
            try:
                if fd is not None and not promoted:
                    parent.check();cache.check()
                    if identity(os.stat(name,dir_fd=cache.fd,follow_symlinks=False)) != ident:
                        raise ValueError('stage changed; recovery data retained')
                    problems=[]
                    for filename,expected in reversed(created):
                        try:
                            s=os.stat(filename,dir_fd=fd,follow_symlinks=False)
                            if identity(s)!=expected:raise ValueError('file replaced')
                            os.unlink(filename,dir_fd=fd)
                        except FileNotFoundError:pass
                        except (ValueError,OSError) as exc:problems.append(filename+': '+str(exc))
                    try:os.rmdir(name,dir_fd=cache.fd)
                    except OSError as exc:problems.append(str(exc))
                    if problems:raise ValueError('cleanup incomplete; recovery data retained: '+'; '.join(problems))
            finally:
                if fd is not None:os.close(fd)

def main():
    p=argparse.ArgumentParser(description='Explicit Bismap preparation; no automatic download or scientific resource choice.')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('list',help='show the fixed single-member catalog, offline')
    v=sub.add_parser('verify',help='validate the complete immutable member root, offline');v.add_argument('root')
    g=sub.add_parser('install',help='install one explicit member; never overwrite an existing root')
    g.add_argument('--resource',required=True);g.add_argument('--resource-root',required=True,help='existing writable parent; installed root is PARENT/RESOURCE')
    g.add_argument('--source',help='local bigWig instead of downloading');g.add_argument('--sha256');g.add_argument('--assembly');g.add_argument('--kmer',type=int);g.add_argument('--license-note')
    g.add_argument('--allow-network',action='store_true');g.add_argument('--accept-resource-terms',action='store_true');g.add_argument('--dry-run',action='store_true')
    args=p.parse_args()
    if args.command=='list':print(json.dumps(CATALOG,indent=2))
    elif args.command=='verify':print(json.dumps(verify(args.root),indent=2))
    else:install(args)

if __name__=='__main__':
    try:
        def interrupted(signum,frame):
            try:os.write(2,b'methyldackel-resources: interrupted; owned staging cleanup; download cache retained\n')
            except OSError:pass
            raise SystemExit(128+signum)
        for sig in CATCH:signal.signal(sig,interrupted)
        main()
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        print('methyldackel-resources: '+str(exc),file=sys.stderr)
        sys.exit(1)
