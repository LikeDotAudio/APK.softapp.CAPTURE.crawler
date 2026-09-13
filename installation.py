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

def install_dependencies():
    """Installs dependencies for the system Python (no virtual environment)."""
    python = "/usr/bin/python3" if os.name != "nt" and os.path.exists("/usr/bin/python3") else sys.executable
    print(f"Installing dependencies for {python}...")

    base_command = [python, "-m", "pip", "install", "--user", "-r", REQUIREMENTS]

    try:
        subprocess.check_call(base_command)
    except subprocess.CalledProcessError:
        # Debian/Ubuntu mark the system Python as externally managed (PEP 668).
        # --user still installs into ~/.local only, leaving distro packages alone.
        print("Retrying with --break-system-packages (PEP 668 externally-managed environment)...")
        subprocess.check_call(base_command + ["--break-system-packages"])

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

if __name__ == "__main__":
    install_dependencies()
    install_desktop_shortcut()
