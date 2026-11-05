# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
# main.py — opens the desktop app. A common mistake (no tkinter, a module not
# installed, no desktop to open on) prints apkaudio_contracts.problems'
# problem_text with its fix, via cli_problems.guarded — not a traceback.

import os
import sys

# Ensure src is in path if needed (though standard import should work if run from root)
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from cli_problems import guarded


def main():
    import tkinter as tk
    from src.gui_module import FolderCrawlerApp
    root = tk.Tk()
    start_directory = os.path.dirname(os.path.abspath(__file__))
    FolderCrawlerApp(root, start_directory)
    root.mainloop()


if __name__ == "__main__":
    sys.exit(guarded(main))
