"""Tiny lazy-import helpers for action modules.

Action files are all imported at HUD startup by core.action_loader so their
TOOL declarations can be registered. Several of them need large optional
libraries (OpenCV, Playwright, PyAutoGUI, dnspython, ...) only when the user
actually triggers that tool. Importing those libraries eagerly at discovery
kept ~100+ MB resident in a process that might never use them; these helpers
load them on first use instead.

Attribute writes before the real module is loaded are queued and replayed after
the import (so ``pyautogui.FAILSAFE = True`` at module level stays lazy too).
"""
from __future__ import annotations

import importlib
import importlib.util
import sys

_MISSING = object()


def module_available(name: str) -> bool:
    """True when *name* can be imported, without importing it."""
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


class LazyModule:
    """Stand-in for a module that imports the real one on first use.

    Attribute reads and writes behave like the real module. Writes are also
    mirrored onto the real module once it is loaded, so libraries that read
    their own module globals (e.g. ``pyautogui.PAUSE``) see them.
    """

    def __init__(self, name: str, ensure: tuple[str, ...] = ()):
        object.__setattr__(self, "_name", name)
        object.__setattr__(self, "_ensure", tuple(ensure))
        object.__setattr__(self, "_mod", None)
        object.__setattr__(self, "_pending", {})
        object.__setattr__(self, "_orig", {})

    def _load(self):
        mod = object.__getattribute__(self, "_mod")
        if mod is None:
            name = object.__getattribute__(self, "_name")
            for extra in object.__getattribute__(self, "_ensure"):
                importlib.import_module(extra)
            if object.__getattribute__(self, "_ensure"):
                mod = sys.modules[name]
            else:
                mod = importlib.import_module(name)
            object.__setattr__(self, "_mod", mod)
            for key, value in object.__getattribute__(self, "_pending").items():
                setattr(mod, key, value)
            object.__getattribute__(self, "_pending").clear()
        return mod

    def __getattr__(self, item):
        return getattr(self._load(), item)

    def __setattr__(self, item, value):
        if item.startswith("_"):
            object.__setattr__(self, item, value)
            return
        mod = object.__getattribute__(self, "_mod")
        pending = object.__getattribute__(self, "_pending")
        orig = object.__getattribute__(self, "_orig")
        if item not in orig:
            if mod is not None and hasattr(mod, item):
                orig[item] = getattr(mod, item)
            elif item in pending:
                orig[item] = pending[item]
            else:
                orig[item] = _MISSING
        if mod is None:
            pending[item] = value
        else:
            setattr(mod, item, value)
        # Own instance attribute shadows __getattr__, so reads see the value
        # immediately without forcing the (heavy) import.
        object.__setattr__(self, item, value)

    def __delattr__(self, item):
        if item.startswith("_"):
            object.__delattr__(self, item)
            return
        d = object.__getattribute__(self, "__dict__")
        if item in d:
            object.__delattr__(self, item)
        pending = object.__getattribute__(self, "_pending")
        pending.pop(item, None)
        orig = object.__getattribute__(self, "_orig")
        if item in orig:
            old = orig.pop(item)
            mod = object.__getattribute__(self, "_mod")
            if mod is not None:
                if old is _MISSING:
                    if hasattr(mod, item):
                        delattr(mod, item)
                else:
                    setattr(mod, item, old)
            return
        mod = object.__getattribute__(self, "_mod")
        if mod is not None and hasattr(mod, item):
            # Attribute came straight from the real module, nothing to restore.
            return
        raise AttributeError(item)

    def __repr__(self) -> str:
        return f"<LazyModule {object.__getattribute__(self, '_name')}>"


def lazy_module(name: str, *ensure: str) -> LazyModule:
    """Return a lazy proxy for *name*; *ensure* submodules are imported with it."""
    return LazyModule(name, ensure)
