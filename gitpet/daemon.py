import os
import subprocess
import time

from .state import load_state, save_state
from .pets import unlocked_hats, unlocked_beds
from .utils import run, git_head, new_commit_count


def check_repo(repo, state):
    head = git_head(repo)
    if not head:
        return 0
    old = state["last_seen"].get(repo)
    n = new_commit_count(repo, old, head)
    if n <= 0:
        state["last_seen"][repo] = head
        return 0
    # optional test command
    test_cmd = state.get("test_cmd")
    if test_cmd:
        code, _, _ = run(test_cmd.split(), cwd=repo)
        if code != 0:
            state["last_seen"][repo] = head
            return 0
    state["commits"] = state.get("commits", 0) + n
    state["last_seen"][repo] = head
    # unlock checks
    commits = state["commits"]
    unlocked = set(state.get("unlocked", []))
    for h in unlocked_hats(commits):
        if f"hat:{h}" not in unlocked and h != "none":
            unlocked.add(f"hat:{h}")
    for b in unlocked_beds(commits):
        if f"bed:{b}" not in unlocked and b != "none":
            unlocked.add(f"bed:{b}")
    state["unlocked"] = sorted(unlocked)
    return n


def run_daemon(interval=30):
    while True:
        state = load_state()
        repos = state.get("repos", [])
        total = 0
        for repo in repos:
            if os.path.isdir(repo):
                n = check_repo(repo, state)
                if n:
                    total += n
                    print(f"[gitpet] +{n} commit(s) -> {state['commits']} total", flush=True)
        save_state(state)
        time.sleep(interval)
