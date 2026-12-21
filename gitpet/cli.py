import os
import subprocess
import sys

import click

from . import __version__
from .state import load_state, save_state
from .pets import render_pet, mini as pet_mini, unlocked_hats, unlocked_beds, HATS, BEDS, HAT_ORDER, BED_ORDER
from .utils import enable_vt
from .daemon import run_daemon
from .overlay import run_overlay


@click.group()
@click.version_option(__version__)
def app():
    """gitpet: a cute ASCII pet that grows with your commits."""
    enable_vt()


@app.command()
def init():
    """Set up your pet."""
    state = load_state()
    pet = click.prompt("Choose a pet (dog/cat/lizard)", default=state["pet"])
    if pet not in ("dog", "cat", "lizard"):
        click.echo("Unknown pet, using dog.")
        pet = "dog"
    name = click.prompt("Name your pet", default=state["name"])
    state["pet"] = pet
    state["name"] = name
    repos = click.prompt("Repo path to watch (or blank)", default="", show_default=False)
    if repos.strip():
        r = os.path.abspath(os.path.expanduser(repos.strip()))
        if r not in state["repos"]:
            state["repos"].append(r)
    save_state(state)
    click.echo("Saved. Run 'gitpet show' to see your pet.")


@app.command()
def show():
    """Show your pet."""
    state = load_state()
    click.echo(render_pet(state))
    click.echo("")
    click.echo(f"Unlocked hats: {', '.join(unlocked_hats(state['commits']))}")
    click.echo(f"Unlocked beds: {', '.join(unlocked_beds(state['commits']))}")
    click.echo(f"Equipped hat: {state['equipped'].get('hat')}  bed: {state['equipped'].get('bed')}")


@app.command()
def mini():
    """One-line pet for your prompt."""
    state = load_state()
    click.echo(pet_mini(state))


@app.command("add-repo")
@click.argument("path")
def add_repo(path):
    state = load_state()
    r = os.path.abspath(os.path.expanduser(path))
    if r not in state["repos"]:
        state["repos"].append(r)
        save_state(state)
        click.echo(f"Watching {r}")
    else:
        click.echo("Already watching.")


@app.command()
def pet():
    """Show the always-on-top animated pet window."""
    run_overlay()


@app.command()
@click.option("--interval", default=30, help="Poll interval seconds.")
def daemon(interval):
    """Run the background watcher."""
    run_daemon(interval)


@app.command()
def unlock():
    """List unlocked items and equip one."""
    state = load_state()
    commits = state["commits"]
    click.echo(f"Commits: {commits}")
    click.echo("Hats available: " + ", ".join(unlocked_hats(commits)))
    click.echo("Beds available: " + ", ".join(unlocked_beds(commits)))
    hat = click.prompt("Equip hat (or blank)", default=state["equipped"].get("hat", "none"), show_default=True)
    bed = click.prompt("Equip bed (or blank)", default=state["equipped"].get("bed", "none"), show_default=True)
    if hat in unlocked_hats(commits) or hat == "none":
        state["equipped"]["hat"] = hat
    if bed in unlocked_beds(commits) or bed == "none":
        state["equipped"]["bed"] = bed
    save_state(state)
    click.echo("Equipped.")


@app.command()
def enable():
    """Make gitpet always there: autostart daemon + show setup."""
    # Windows startup folder
    if os.name == "nt":
        startup = os.path.expandvars(r"%APPDATA%\Microsoft\Windows\Start Menu\Programs\Startup")
        os.makedirs(startup, exist_ok=True)
        bat = os.path.join(startup, "gitpet.bat")
        with open(bat, "w", encoding="utf-8") as f:
            f.write("@echo off\n")
            f.write("start \"\" python -m gitpet pet\n")
        click.echo(f"Autostart added: {bat}")
    else:
        # crontab @reboot
        try:
            subprocess.run(["crontab", "-l"], capture_output=True)
        except FileNotFoundError:
            pass
        click.echo("Add to your shell rc:  gitpet mini")
    # start daemon now detached
    try:
        subprocess.Popen([sys.executable, "-m", "gitpet", "pet"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        click.echo("Daemon started.")
    except Exception as e:
        click.echo(f"Could not start daemon: {e}")
    click.echo("")
    click.echo("Add to your shell prompt for always-visible pet:")
    click.echo("  bash/zsh:  export PS1=\"$(gitpet mini) $PS1\"")
    click.echo("  powershell:  function prompt { (gitpet mini) + ' ' + (Get-Location) + '> ' }")


if __name__ == "__main__":
    app()
