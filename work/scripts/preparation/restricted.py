"""Separate single-purpose local reader processes, no study I/O on import.

The readers are trusted, reviewed code. Reduce their capabilities before any
row is received. No shell, filesystem access or new connections are needed
after initialization. The parent validates both outputs, never prints them.
"""
import ctypes
import errno
import json
import os
from pathlib import Path
import resource
import select
import socket
import subprocess
import sys


def require(value):
    if not value:
        raise ValueError('restricted reader check failed')


READY = b'local-only-v1\n'
READERS = ('visible', 'crosscheck')


def limit():
    # Linux libseccomp. Deny all calls other than the required operations.
    libc = ctypes.CDLL(None, use_errno=True)
    sec = ctypes.CDLL('libseccomp.so.2')
    sec.seccomp_init.argtypes = [ctypes.c_uint32]
    sec.seccomp_init.restype = ctypes.c_void_p
    sec.seccomp_syscall_resolve_name.argtypes = [ctypes.c_char_p]
    sec.seccomp_rule_add.argtypes = [ctypes.c_void_p, ctypes.c_uint32,
                                    ctypes.c_int, ctypes.c_uint]
    sec.seccomp_load.argtypes = [ctypes.c_void_p]
    sec.seccomp_release.argtypes = [ctypes.c_void_p]
    sec.seccomp_release.restype = None
    require(libc.prctl(38,1,0,0,0) == 0)  # PR_SET_NO_NEW_PRIVS
    require(libc.prctl(4,0,0,0,0) == 0)   # non-dumpable
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    resource.setrlimit(resource.RLIMIT_CPU,(20,20))
    resource.setrlimit(resource.RLIMIT_AS,(384 << 20,384 << 20))
    ctx = sec.seccomp_init(0x00050000 | errno.EPERM)
    require(ctx)
    keep = ('read write close exit exit_group brk mmap munmap mprotect mremap madvise '
            'futex clock_gettime rt_sigreturn rt_sigaction rt_sigprocmask sigaltstack '
            'sched_yield restart_syscall').split()
    for name in keep:
        number = sec.seccomp_syscall_resolve_name(name.encode('ascii'))
        require(number >= 0 and sec.seccomp_rule_add(ctx,0x7fff0000,number,0) == 0)
    require(sec.seccomp_load(ctx) == 0)
    sec.seccomp_release(ctx)


def require_denied(fn):
    try:
        fn()
    except OSError as e:
        require(e.errno == errno.EPERM)
    else:
        raise ValueError('missing access restriction')


def worker(name):
    require(name in READERS and sys.flags.isolated and sys.flags.no_site
            and sys.dont_write_bytecode and __debug__ and sys.platform == 'linux')
    require(not (set(os.environ) - {'LC_ALL', 'LC_CTYPE'}))
    here = Path(__file__).resolve()
    sys.path.insert(0,str(here.parent))
    reader = __import__(name)
    require(Path(reader.__file__).resolve() == here.parent/(name+'.py'))
    # Untrusted row text never arrives before the negative controls.
    limit()
    require_denied(lambda: os.open(str(here),os.O_RDONLY))
    require_denied(lambda: socket.socket(socket.AF_INET,socket.SOCK_STREAM))
    require_denied(lambda: socket.socket(socket.AF_UNIX,socket.SOCK_STREAM))
    sys.stdout.buffer.write(READY)
    sys.stdout.buffer.flush()
    inputs = json.loads(sys.stdin.buffer.read(12_000_000))
    values = reader.extract(inputs)
    sys.stdout.buffer.write(json.dumps(values,allow_nan=False).encode('ascii'))
    sys.stdout.buffer.flush()


def read_isolated(name, rows):
    require(type(name) is str and name in READERS)
    # No private metadata may cross the pipe even when the worker would reject it.
    require(type(rows) is list)
    for row in rows:
        require(type(row) is dict and row.keys() == {'source','text'}
                and all(type(k) is str and type(v) is str for k,v in row.items())
                and row['source'] in {'contracts_register','contracts_finder','find_a_tender',
                                     'company_register','payments','payment_reports',
                                     'slavery_register','ownership'})
    raw = json.dumps(rows,ensure_ascii=False,allow_nan=False).encode('utf8')
    require(len(raw) < 12_000_000)
    with subprocess.Popen([sys.executable,'-I','-B','-S',str(Path(__file__).resolve()),name],
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL, env={'LC_ALL':'C.UTF-8'},
                          close_fds=True, cwd=Path(__file__).resolve().parent) as child:
        try:
            require(select.select([child.stdout],[],[],12)[0])
            require(child.stdout.readline(64) == READY)
            result,_ = child.communicate(raw, timeout=30)
            require(child.returncode == 0)
            decoded = json.loads(result)
            require(type(decoded) is list and len(decoded)==len(rows))
            return decoded
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


def compare(rows):
    a,b = [read_isolated(n,rows) for n in READERS]
    require(json.dumps(a,sort_keys=True,allow_nan=False)
            == json.dumps(b,sort_keys=True,allow_nan=False))
    return a


if __name__ == '__main__':
    try:
        worker(sys.argv[1])
    except BaseException:
        os._exit(2)
