"""Capture the companion at the requested display sizes on a disposable emulator."""

import argparse
from io import BytesIO
import os
from pathlib import Path
import re
import subprocess
import time
from xml.etree import ElementTree

from PIL import Image

PACKAGE = "com.deploydulupulangnanti.haloinfinite"
STORE = Path(__file__).resolve().parents[1] / "store"
DEVICES = {
    "phone": ((1080, 1920, 390, "Faces", "Aegis", "01-aegis"),
              (1080, 1920, 390, "Faces", "Cinder", "02-cinder"),
              (1080, 1920, 390, "Display", "Active", "03-display"),
              (1080, 1920, 390, "Display", "Always-on", "04-always-on"),
              (1080, 1920, 390, "Setup", None, "05-setup")),
    "foldable": ((1440, 1440, 320, "Faces", "Aegis", "01-inner-square"),
                 (1600, 1200, 280, "Display", "Active", "02-inner-wide"),
                 (1200, 1920, 460, "Setup", None, "03-outer-portrait")),
    "desktop": ((1920, 1080, 220, "Faces", "Aegis", "01-aegis"),
                (1920, 1080, 220, "Faces", "Vesper", "02-vesper"),
                (1920, 1080, 220, "Display", "Always-on", "03-always-on"),
                (1920, 1080, 220, "Setup", None, "04-setup")),
    "tablet-7": ((1280, 720, 192, "Faces", "Tidal", "01-tidal"),
                 (1280, 720, 192, "Faces", "Cinder", "02-cinder"),
                 (1280, 720, 192, "Display", "Active", "03-display"),
                 (1280, 720, 192, "Setup", None, "04-setup")),
    "tablet-10": ((1920, 1080, 280, "Faces", "Tidal", "01-tidal"),
                  (1920, 1080, 280, "Faces", "Vesper", "02-vesper"),
                  (1920, 1080, 280, "Display", "Active", "03-display"),
                  (1920, 1080, 280, "Setup", None, "04-setup")),
}


class Emulator:
    def __init__(self, serial):
        sdk = os.environ.get("ANDROID_HOME")
        if not sdk and os.name == "nt":
            sdk = str(Path(os.environ["LOCALAPPDATA"]) / "Android/Sdk")
        filename = "adb.exe" if os.name == "nt" else "adb"
        adb = str(Path(sdk) / "platform-tools" / filename) if sdk else "adb"
        if not serial.startswith("emulator-"):
            raise ValueError("Pass the ADB serial of a disposable emulator.")
        self.command = [adb, "-s", serial]

    def run(self, *args):
        return subprocess.check_output(self.command + list(args), timeout=35)

    def controls(self):
        for _ in range(3):
            try:
                result = self.run("shell", "uiautomator", "dump", "/data/local/tmp/orbital-ui.xml")
                if b"dumped to:" not in result:
                    continue
                raw = self.run("shell", "cat", "/data/local/tmp/orbital-ui.xml")
            except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
                continue
            controls = {}
            for element in ElementTree.fromstring(raw).iter("node"):
                name = element.get("text")
                if not name:
                    continue
                left, top, right, bottom = map(int, re.findall(r"\d+", element.get("bounds")))
                if right > left and bottom > top:
                    controls[name] = (str((left+right)//2), str((top+bottom)//2))
            if controls:
                return controls
        raise RuntimeError("Android did not return visible controls.")

    def tap(self, name, controls):
        if name not in controls:
            raise RuntimeError(f"Visible control not found: {name}")
        self.run("shell", "input", "tap", *controls[name])
        time.sleep(1.6)

    def screenshot(self, width, height):
        for _ in range(8):
            data = self.run("exec-out", "screencap", "-p")
            with Image.open(BytesIO(data)) as image:
                if image.size == (width, height) and image.convert("RGB").getbbox():
                    return data
            time.sleep(.6)
        raise RuntimeError(f"Display returned a black frame or wrong size at {width}x{height}.")

    def status_bar(self):
        action = "com.android.systemui.demo"
        self.run("shell", "settings", "put", "global", "sysui_demo_allowed", "1")
        self.run("shell", "am", "broadcast", "-a", action, "-e", "command", "enter")
        self.run("shell", "am", "broadcast", "-a", action, "-e", "command", "clock", "-e", "hhmm", "0828")
        self.run("shell", "am", "broadcast", "-a", action, "-e", "command", "battery",
                 "-e", "level", "76", "-e", "plugged", "false")
        self.run("shell", "am", "broadcast", "-a", action, "-e", "command", "notifications",
                 "-e", "visible", "false")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("serial")
    parser.add_argument("groups", nargs="+", choices=DEVICES)
    args = parser.parse_args()
    emu = Emulator(args.serial)
    if emu.run("shell", "getprop", "sys.boot_completed").strip() != b"1":
        raise RuntimeError("Emulator is still booting.")
    emu.run("shell", "input", "keyevent", "KEYCODE_WAKEUP")
    emu.run("shell", "wm", "dismiss-keyguard")
    emu.run("shell", "settings", "put", "system", "screen_off_timeout", "1800000")
    emu.status_bar()
    for name in ("window_animation_scale", "transition_animation_scale", "animator_duration_scale"):
        emu.run("shell", "settings", "put", "global", name, "0")
    current = None
    for group in args.groups:
        folder = STORE / group
        folder.mkdir(parents=True, exist_ok=True)
        for width, height, density, page, selection, name in DEVICES[group]:
            geometry = width, height, density
            if geometry != current:
                emu.run("shell", "wm", "size", f"{width}x{height}")
                emu.run("shell", "wm", "density", str(density))
                time.sleep(2)
                emu.run("shell", "am", "force-stop", PACKAGE)
                emu.run("shell", "am", "start", "-W", "-n", f"{PACKAGE}/.MainActivity")
                time.sleep(1)
                emu.screenshot(width, height)
                current = geometry
                current_page = "Faces"
                tabs = emu.controls()
                choices = tabs
            if page != current_page:
                emu.tap(page, tabs)
                if selection:
                    choices = emu.controls()
                current_page = page
            if selection:
                emu.tap(selection, choices)
            png = emu.screenshot(width, height)
            target = folder / (name + ".png")
            target.write_bytes(png)
            print(target.relative_to(STORE), flush=True)


if __name__ == "__main__":
    main()
