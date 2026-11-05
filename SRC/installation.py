#!/usr/bin/env python3
# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
import os
import subprocess
import sys

# Determine the absolute path of the project directory
PROJECT_DIRECTORY = os.path.dirname(os.path.abspath(__file__))
DESKTOP_FILE_SOURCE = os.path.join(PROJECT_DIRECTORY, "Crawler.desktop")
DESKTOP_FILE_DESTINATION = os.path.expanduser("~/.local/share/applications/Crawler.desktop")
ICON_PATH = os.path.join(PROJECT_DIRECTORY, "crawler_icon.svg")
EXEC_PATH = os.path.join(PROJECT_DIRECTORY, "run_crawler.sh")
REQUIREMENTS = os.path.join(PROJECT_DIRECTORY, "requirements.txt")

VENV = os.path.join(PROJECT_DIRECTORY, ".venv")
# CAPTURE.WebScraper -- the crawler the Web Crawler tab drives -- as a package:
# the sibling checkout in the monorepo when there is one, else its repository.
# PROJECT_DIRECTORY is the stack's SRC/; the sibling stack sits two levels up.
WEBSCRAPER_CHECKOUT = os.path.join(os.path.dirname(os.path.dirname(PROJECT_DIRECTORY)), "CAPTURE.WebScraper")
WEBSCRAPER_REMOTE = "git+https://github.com/LikeDotAudio/APK.softapp.CAPTURE.WebScraper.git"


def venv_python():
    return os.path.join(VENV, "Scripts" if os.name == "nt" else "bin", "python")


def install_dependencies():
    """Installs dependencies into this app's own venv (.venv), never the system
    Python: no --user, no --break-system-packages (2026-10-30 audit).

    --system-site-packages so the distro's tkinter (python3-tk) is visible; the
    pinned requirements still win inside the venv."""
    base = "/usr/bin/python3" if os.name != "nt" and os.path.exists("/usr/bin/python3") else sys.executable
    if not os.path.exists(venv_python()):
        print(f"Creating {VENV} from {base}...")
        subprocess.check_call([base, "-m", "venv", "--system-site-packages", VENV])
    python = venv_python()
    print(f"Installing dependencies into {VENV}...")
    subprocess.check_call([python, "-m", "pip", "install", "-r", REQUIREMENTS])
    source = WEBSCRAPER_CHECKOUT if os.path.isfile(os.path.join(WEBSCRAPER_CHECKOUT, "pyproject.toml")) else WEBSCRAPER_REMOTE
    print(f"Installing CAPTURE.WebScraper from {source}...")
    subprocess.check_call([python, "-m", "pip", "install", source])


def install_desktop_shortcut():
    """Writes the launcher into ~/.local/share/applications, resolving Exec= and
    Icon= to this checkout.

    The tracked Crawler.desktop is a TEMPLATE and is never written to. It used to
    be: update_desktop_file() rewrote it in place with os.path.abspath() paths
    and then copied it, so running the installer committed one machine's home
    directory, and the version in git pointed at
    /home/anthony/Documents/GitProjects/Crawler -- a pre-monorepo directory that
    does not exist (PLAN-125.02). A file a program rewrites is a generated file
    and does not belong in git in that form.

    The substitution happens here, on the way out, so the template keeps its
    relative placeholders and `git diff` stays clean after an install.
    """
    print(f"Installing desktop shortcut to {DESKTOP_FILE_DESTINATION}...")

    with open(DESKTOP_FILE_SOURCE, "r") as f:
        lines = f.readlines()

    os.makedirs(os.path.dirname(DESKTOP_FILE_DESTINATION), exist_ok=True)
    with open(DESKTOP_FILE_DESTINATION, "w") as f:
        for line in lines:
            if line.startswith("Exec="):
                f.write(f'Exec="{EXEC_PATH}"\n')
            elif line.startswith("Icon="):
                f.write(f"Icon={ICON_PATH}\n")
            else:
                f.write(line)

    os.chmod(DESKTOP_FILE_DESTINATION, 0o755)

    # Ensure run_crawler.sh is executable
    os.chmod(EXEC_PATH, 0o755)
    
    print("Installation complete. You should now find 'Crawler' in your applications menu and can pin it to your taskbar.")

def main():
    try:
        install_dependencies()
    except subprocess.CalledProcessError as error:
        # pip / venv already printed why; say which step and the way back.
        from cli_problems import fail
        fail("script_error", detail=f"`{' '.join(map(str, error.cmd))}` exited {error.returncode}",
             fix=["Read the pip / venv message just above (no network, or a package that would not build, is the usual cause).",
                  "No venv module? sudo apt install python3-venv, then run installation.py again."])
    install_desktop_shortcut()


if __name__ == "__main__":
    # A common mistake prints cli_problems' (apkaudio_contracts.problems) plain text, not a traceback.
    from cli_problems import guarded
    sys.exit(guarded(main))
