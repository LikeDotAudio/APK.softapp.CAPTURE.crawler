# Part of the APK.audio project — http://APK.audio — made by Anthony Kuzub
# MIT Licence. Free, for everyone, for ever. Full text in LICENSE at the root.
"""Reads and writes the crawler's config.ini -- MRU folders and run state.

Owns persistence of GUI state between runs. Everything here is one machine's
local state, never repository content, which is why the file it writes is
gitignored (see _load_config).

The file is rewritten on EVERY crawl, so anything a person hand-edits into it is
lost at the next run. config.ini.example is the tracked seed; config.ini is not
tracked and a fresh checkout will not have one.
"""

import configparser
import os
import datetime

class ConfigManager:
    def __init__(self):
        here = os.path.dirname(__file__)
        self.config_path = os.path.join(here, 'config.ini')
        self.example_path = os.path.join(here, 'config.ini.example')
        self.config = configparser.ConfigParser()
        self._load_config()

    def _load_config(self):
        # config.ini is NOT tracked: this file rewrites it on every crawl, and
        # tracked it carried 603 dated [ProcessLog] lines and twenty absolute
        # paths off one machine into every clone (PLAN-125.02). A fresh checkout
        # therefore has only config.ini.example, and the first run seeds from it.
        if not os.path.exists(self.config_path) and os.path.exists(self.example_path):
            self.config.read(self.example_path)
            self._save_config()
        elif os.path.exists(self.config_path):
            self.config.read(self.config_path)
        
        # Ensure sections exist
        if 'General' not in self.config:
            self.config['General'] = {}
        if 'ProcessLog' not in self.config:
            self.config['ProcessLog'] = {}

    def get_last_folder(self):
        return self.config['General'].get('last_folder', '')

    def set_last_folder(self, path):
        self.config['General']['last_folder'] = path
        self._add_recent_folder(path)
        self._save_config()

    def _add_recent_folder(self, path):
        recents = self.get_recent_folders()
        if path in recents:
            recents.remove(path)
        recents.insert(0, path)
        # Keep max 20
        recents = recents[:20]
        self.config['General']['recent_folders'] = '||'.join(recents)

    def get_recent_folders(self):
        raw = self.config['General'].get('recent_folders', '')
        if not raw:
            # Fallback: if we have a last_folder but no recents list, use it
            last = self.get_last_folder()
            if last:
                return [last]
            return []
        return raw.split('||')

    def get_make_zip(self):
        return self.config['General'].getboolean('make_zip', True)

    def set_make_zip(self, value):
        self.config['General']['make_zip'] = str(value)
        self._save_config()

    def get_web_url(self):
        return self.config['General'].get('web_url', '')

    def set_web_url(self, url):
        self.config['General']['web_url'] = url
        self._save_config()

    def get_pdf_folder(self):
        return self.config['General'].get('pdf_folder', '')

    def set_pdf_folder(self, path):
        self.config['General']['pdf_folder'] = path
        self._save_config()

    def get_pdf_output_folder(self):
        return self.config['General'].get('pdf_output_folder', '')

    def set_pdf_output_folder(self, path):
        self.config['General']['pdf_output_folder'] = path
        self._save_config()

    def get_pdf_filter(self):
        return self.config['General'].get('pdf_filter', '')

    def set_pdf_filter(self, value):
        self.config['General']['pdf_filter'] = value
        self._save_config()

    def get_selected_extensions(self):
        raw = self.config['General'].get('selected_extensions', '')
        if not raw:
            return []
        return raw.split('||')

    def set_selected_extensions(self, extensions):
        self.config['General']['selected_extensions'] = '||'.join(extensions)
        self._save_config()

    def get_drive_url(self):
        """The folder 'Zip & Drive' opens, from config.ini's `drive_url`. Empty when
        unset: a default here would be one person's private Drive folder shipped to
        every clone, so an unset URL opens nothing and says so."""
        return self.config['General'].get('drive_url', '').strip()

    def log_process(self, action, details):
        """
        Logs a process action with a timestamp.
        """
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        # We use the timestamp as the key to ensure uniqueness and order
        log_entry = f"{action}: {details}"
        self.config['ProcessLog'][timestamp] = log_entry
        self._save_config()

    def _save_config(self):
        try:
            with open(self.config_path, 'w') as configfile:
                self.config.write(configfile)
        except Exception as e:
            print(f"Error saving config: {e}")
