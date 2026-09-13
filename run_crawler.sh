#!/bin/bash
# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.

# Navigate to the script's directory
cd "$(dirname "$0")"

# Run the application with the system Python (no virtual environment).
# VIRTUAL_ENV is cleared so an editor-activated venv cannot hijack the run.
unset VIRTUAL_ENV
exec /usr/bin/python3 main.py
