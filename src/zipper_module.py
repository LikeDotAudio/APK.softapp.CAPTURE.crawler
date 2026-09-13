# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Zips a finished output directory. One function, and that is the whole module.

Kept separate from saver_module because zipping is the only step that runs after
every handle is closed -- folding it in would give DataSaver a reason to care
whether it had finished, which is exactly the coupling that produces a truncated
archive.
"""

import shutil
import inspect
import os
from .utils_module import debug_log, current_version

def zip_output_directory(output_dir, log_callback=None):
    """
    Zips the output directory.
    """
    current_file = os.path.basename(__file__)
    current_function = inspect.currentframe().f_code.co_name
    
    try:
        zip_filename = output_dir
        shutil.make_archive(zip_filename, 'zip', output_dir)
        
        message = f"✅ Zipped output directory to: {zip_filename}.zip"
        if log_callback:
            log_callback(message, "header")
            
        debug_log(message=f"Zipped output directory to: {zip_filename}.zip. ✅",
                  file=current_file, version=current_version, function=current_function)
        return True
    except Exception as e:
        message = f"❌ Error zipping directory: {e}"
        if log_callback:
            log_callback(message, "header")
        debug_log(message=f"Error zipping directory: {e}. ❌",
                  file=current_file, version=current_version, function=current_function)
        return False
