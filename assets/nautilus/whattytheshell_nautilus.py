"""Nautilus 4 (GNOME Files) extension to open folders in WhattyTheShell! (WTS!)."""

import os
import shutil
import subprocess
from urllib.parse import unquote, urlparse

import gi

gi.require_version("Nautilus", "4.0")
from gi.repository import GObject, Nautilus  # noqa: E402


def _find_whatty_binary() -> str:
    for candidate in ("whatty", "wts"):
        found = shutil.which(candidate)
        if found:
            return found
    for path in (
        os.path.expanduser("~/.local/bin/whatty"),
        "/usr/local/bin/whatty",
        "/usr/bin/whatty",
    ):
        if os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return "whatty"


def _uri_to_local_dir(file_info: Nautilus.FileInfo) -> str | None:
    uri = file_info.get_uri()
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return None
    path = unquote(parsed.path)
    if not path:
        return None
    if os.path.isdir(path):
        return path
    parent = os.path.dirname(path)
    if os.path.isdir(parent):
        return parent
    return None


def _open_in_wts(target_dir: str) -> None:
    binary = _find_whatty_binary()
    subprocess.Popen(
        [binary, target_dir],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


class WhattyTheShellExtension(GObject.GObject, Nautilus.MenuProvider):
    """Adds 'Abrir com WTS!' to the Nautilus context menu."""

    def _make_item(self, name: str, target_dir: str) -> Nautilus.MenuItem:
        item = Nautilus.MenuItem(
            name=name,
            label="Abrir com WTS!",
            tip=f"Abrir {target_dir} em uma nova aba do WhattyTheShell!",
            icon="io.github.whattytheshell",
        )
        item.connect("activate", lambda _menu_item, d=target_dir: _open_in_wts(d))
        return item

    def get_file_items(self, files):
        if len(files) != 1:
            return []
        target_dir = _uri_to_local_dir(files[0])
        if not target_dir:
            return []
        return [self._make_item("WhattyTheShell::OpenFileFolder", target_dir)]

    def get_background_items(self, current_folder):
        target_dir = _uri_to_local_dir(current_folder)
        if not target_dir:
            return []
        return [self._make_item("WhattyTheShell::OpenBackgroundFolder", target_dir)]
