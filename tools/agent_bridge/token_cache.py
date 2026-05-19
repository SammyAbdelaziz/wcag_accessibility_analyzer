"""MSAL token cache backed by a local JSON file.

Copied from the workshop Python PoC at
``Agentic Solutions in Copilot/Python PoC Agent/client/src/local_token_cache.py``
so the bridge has no runtime dependency on that out-of-tree project.

LOCAL DEV TOOL — DO NOT DEPLOY.
"""

from __future__ import annotations

import json
import os.path

from msal import TokenCache


class LocalTokenCache(TokenCache):
    def __init__(self, cache_location: str):
        super().__init__()
        self.__cache_location = cache_location
        self.__has_state_changed = False

        if not os.path.exists(self.__cache_location):
            with self._lock:
                if not os.path.exists(self.__cache_location):
                    with open(self.__cache_location, "w", encoding="utf-8") as f:
                        json.dump({}, f)
        else:
            with self._lock:
                with open(self.__cache_location, "r", encoding="utf-8") as f:
                    self._cache = json.load(f)

    def add(self, event, **kwargs):
        super().add(event, **kwargs)
        self.__has_state_changed = True

    def modify(self, credential_type, old_entry, new_key_value_pairs=None):
        super().modify(credential_type, old_entry, new_key_value_pairs)
        self.__has_state_changed = True

    def serialize(self):
        if self.__has_state_changed:
            with self._lock:
                if self.__has_state_changed:
                    with open(self.__cache_location, "w", encoding="utf-8") as f:
                        json.dump(self._cache, f)
                        self.__has_state_changed = False
                        return json.dumps(self._cache)
        return json.dumps(self._cache)
