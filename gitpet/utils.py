import os
import subprocess
import sys


def enable_vt():
    if os.name == "nt":
        try:
            import ctypes
            kernel32 = ctypes.windll.kernel32
            handle = kernel32.GetStdHandle(-11)
            mode = ctypes.c_uint()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                mode.value |= 0x0004
                kernel32.SetConsoleMode(handle, mode)
        except Exception:
            pass


def run(cmd, cwd=None):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
        return r.returncode, r.stdout.strip(), r.stderr.strip()
    except FileNotFoundError:
        return 127, "", "not found"


def git_head(repo):
    code, out, _ = run(["git", "-C", repo, "rev-parse", "HEAD"])
    if code != 0:
        return None
    return out


def new_commit_count(repo, old_sha, new_sha):
    if not old_sha or old_sha == new_sha:
        return 0 if old_sha == new_sha else 1
    code, out, _ = run(["git", "-C", repo, "rev-list", "--count", f"{old_sha}..{new_sha}"])
    if code != 0 or not out.isdigit():
        return 1
    n = int(out)
    return n if n > 0 else 1
