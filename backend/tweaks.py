"""Switchboard tweak definitions.

Every tweak is a fixed, predefined change. The browser only ever sends a tweak
id and a true/false value, never a command, so nothing from the web page can
run arbitrary code.

"enabled" means the optimization is applied. Reverting restores the Windows
default.

On non-Windows systems the tweaks run in demo mode (state kept in memory), so
you can develop the app on any OS.
"""
from __future__ import annotations

import subprocess
import sys

IS_WINDOWS = sys.platform == "win32"
if IS_WINDOWS:
    import ctypes
    import winreg

    HIVES = {"HKCU": winreg.HKEY_CURRENT_USER, "HKLM": winreg.HKEY_LOCAL_MACHINE}
    KINDS = {"dword": winreg.REG_DWORD, "sz": winreg.REG_SZ}

_demo_state: dict[str, bool] = {}


def is_admin() -> bool:
    if not IS_WINDOWS:
        return False
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


class Tweak:
    def __init__(self, id, name, description, category, risk="low", needs_admin=False):
        self.id = id
        self.name = name
        self.description = description
        self.category = category
        self.risk = risk  # "low" or "medium"
        self.needs_admin = needs_admin

    # Subclasses implement these two for real Windows changes.
    def _is_on(self) -> bool:
        raise NotImplementedError

    def _set(self, enabled: bool) -> None:
        raise NotImplementedError

    def is_on(self) -> bool:
        return self._is_on() if IS_WINDOWS else _demo_state.get(self.id, False)

    def set(self, enabled: bool) -> None:
        if IS_WINDOWS:
            self._set(enabled)
        else:
            _demo_state[self.id] = enabled

    def public(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "risk": self.risk,
            "needs_admin": self.needs_admin,
            "enabled": self.is_on(),
        }


class RegTweak(Tweak):
    """A single registry value. `off=None` means the value is deleted on revert."""

    def __init__(self, *, hive, path, value, kind, on, off, **kw):
        super().__init__(**kw)
        self.hive, self.path, self.value, self.kind = hive, path, value, kind
        self.on, self.off = on, off

    def _is_on(self) -> bool:
        try:
            with winreg.OpenKey(HIVES[self.hive], self.path) as key:
                return winreg.QueryValueEx(key, self.value)[0] == self.on
        except FileNotFoundError:
            return False

    def _set(self, enabled: bool) -> None:
        data = self.on if enabled else self.off
        with winreg.CreateKeyEx(HIVES[self.hive], self.path, 0, winreg.KEY_SET_VALUE) as key:
            if data is None:
                try:
                    winreg.DeleteValue(key, self.value)
                except FileNotFoundError:
                    pass
            else:
                winreg.SetValueEx(key, self.value, 0, KINDS[self.kind], data)


class HibernateTweak(Tweak):
    def _is_on(self) -> bool:
        try:
            with winreg.OpenKey(
                winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Power"
            ) as key:
                return winreg.QueryValueEx(key, "HibernateEnabled")[0] == 0
        except FileNotFoundError:
            return False

    def _set(self, enabled: bool) -> None:
        result = subprocess.run(
            ["powercfg", "/hibernate", "off" if enabled else "on"],
            capture_output=True, text=True, creationflags=0x08000000,
        )
        if result.returncode != 0:
            raise PermissionError(result.stderr.strip() or "powercfg failed")


PERSONALIZE = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
CDM = r"Software\Microsoft\Windows\CurrentVersion\ContentDeliveryManager"

TWEAKS: list[Tweak] = [
    RegTweak(
        id="transparency", name="Turn off transparency effects",
        description="Removes the see-through blur on the taskbar, Start menu and windows. Uses less GPU power.",
        category="Appearance", hive="HKCU", path=PERSONALIZE,
        value="EnableTransparency", kind="dword", on=0, off=1,
    ),
    RegTweak(
        id="window_animations", name="Turn off window animations",
        description="Windows open, minimize and close instantly instead of animating.",
        category="Appearance", hive="HKCU", path=r"Control Panel\Desktop\WindowMetrics",
        value="MinAnimate", kind="sz", on="0", off="1",
    ),
    RegTweak(
        id="menu_delay", name="Remove menu delay",
        description="Menus open right away instead of after a short pause.",
        category="Appearance", hive="HKCU", path=r"Control Panel\Desktop",
        value="MenuShowDelay", kind="sz", on="0", off="400",
    ),
    RegTweak(
        id="startup_delay", name="Skip the startup app delay",
        description="Apps in your startup list launch right after sign-in instead of waiting a few seconds.",
        category="Startup", hive="HKCU",
        path=r"Software\Microsoft\Windows\CurrentVersion\Explorer\Serialize",
        value="StartupDelayInMSec", kind="dword", on=0, off=None,
    ),
    RegTweak(
        id="game_bar", name="Turn off Xbox Game Bar recording",
        description="Stops background game capture, which can lower frame rates while gaming.",
        category="Gaming", hive="HKCU",
        path=r"Software\Microsoft\Windows\CurrentVersion\GameDVR",
        value="AppCaptureEnabled", kind="dword", on=0, off=1,
    ),
    RegTweak(
        id="suggestions", name="Turn off suggested content",
        description="Hides tips and promoted apps in Settings and the Start menu.",
        category="Privacy", hive="HKCU", path=CDM,
        value="SubscribedContent-338389Enabled", kind="dword", on=0, off=1,
    ),
    RegTweak(
        id="advertising_id", name="Turn off advertising ID",
        description="Stops apps from using a unique ID to show you personalized ads.",
        category="Privacy", hive="HKCU",
        path=r"Software\Microsoft\Windows\CurrentVersion\AdvertisingInfo",
        value="Enabled", kind="dword", on=0, off=1,
    ),
    HibernateTweak(
        id="hibernation", name="Turn off hibernation",
        description="Frees disk space equal to about 40% of your RAM. Also turns off Fast Startup.",
        category="Storage", risk="medium", needs_admin=True,
    ),
]

BY_ID = {t.id: t for t in TWEAKS}


def create_restore_point() -> str:
    if not IS_WINDOWS:
        return "Demo mode: no restore point was created."
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command",
         'Checkpoint-Computer -Description "Switchboard" '
         "-RestorePointType MODIFY_SETTINGS -ErrorAction Stop"],
        capture_output=True, text=True, timeout=180, creationflags=0x08000000,
    )
    if result.returncode != 0:
        raise RuntimeError(
            result.stderr.strip()
            or "Windows could not create a restore point. Make sure System Protection is on."
        )
    return "Restore point created."
