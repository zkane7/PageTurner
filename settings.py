import json
import logging
from pathlib import Path


class Settings:
    """
    Persistent application settings.

    Stored as JSON in the application directory.
    """

    def __init__(self, filename="settings.json"):
        self.path = Path(filename)

        self.defaults = {
            "last_pdf": "",
            "last_page": 0,

            "viewer": {
                "zoom": 3.0,
                "cache_pages": 10
            },

            "midi": {
                "enabled": False,
                "type": "",
                "channel": 0,
                "controller": 0,
                "threshold": 64,
                "debounce_ms": 300
            }
        }

        self.data = {}

        self.load()

    def load(self):
        """
        Load settings from disk.
        """

        if not self.path.exists():
            logging.info(
                "No settings file found. Creating defaults."
            )

            self.data = self.defaults.copy()
            self.save()

            return

        try:
            with open(
                self.path,
                "r",
                encoding="utf-8"
            ) as file:
                self.data = json.load(file)

            logging.info(
                "Settings loaded"
            )

            self._merge_defaults()

        except Exception:
            logging.exception(
                "Failed loading settings. Resetting."
            )

            self.data = self.defaults.copy()
            self.save()

    def save(self):
        """
        Save settings to disk.
        """

        try:
            with open(
                self.path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    self.data,
                    file,
                    indent=4
                )

            logging.info(
                "Settings saved"
            )

        except Exception:
            logging.exception(
                "Failed saving settings"
            )

    def _merge_defaults(self):
        """
        Add new settings when the app updates.
        """

        changed = False

        for key, value in self.defaults.items():

            if key not in self.data:
                self.data[key] = value
                changed = True

            elif isinstance(value, dict):

                for subkey, subvalue in value.items():

                    if subkey not in self.data[key]:
                        self.data[key][subkey] = subvalue
                        changed = True

        if changed:
            self.save()

    def get(self, key, default=None):
        return self.data.get(
            key,
            default
        )

    def set(self, key, value):
        self.data[key] = value
        self.save()

    def get_midi(self):
        return self.data["midi"]

    def update_midi(self, midi_settings):
        self.data["midi"] = midi_settings
        self.save()