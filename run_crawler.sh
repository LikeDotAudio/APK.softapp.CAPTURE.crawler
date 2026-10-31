#!/bin/bash
# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.

# Navigate to the script's directory
cd "$(dirname "$0")"

# Run with this app's own venv (installation.py creates .venv), else the
# system Python. VIRTUAL_ENV is cleared so an editor-activated venv of some
# other project cannot hijack the run.
unset VIRTUAL_ENV
if [ -x .venv/bin/python ]; then
  exec .venv/bin/python main.py
fi
exec /usr/bin/python3 main.py
