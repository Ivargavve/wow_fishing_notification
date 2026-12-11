"""Puts a "WoW Fishing" shortcut on your desktop that starts fish.py in its own window."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
SHORTCUT_NAME = "WoW Fishing.lnk"


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def main():
    # Prefer the PATH launcher: Microsoft Store Python's sys.executable lives in a
    # versioned package folder that breaks when Python updates.
    python = shutil.which("python") or sys.executable
    script = f"""
$desktop = [Environment]::GetFolderPath('Desktop')
$path = Join-Path $desktop {ps_quote(SHORTCUT_NAME)}
$shortcut = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
$shortcut.TargetPath = {ps_quote(python)}
$shortcut.Arguments = {ps_quote(f'"{PROJECT_DIR / "fish.py"}"')}
$shortcut.WorkingDirectory = {ps_quote(PROJECT_DIR)}
$shortcut.Description = 'Start WoW fishing notifications'
$shortcut.Save()
Write-Output $path
"""
    # Full path because some shells leave System32 off PATH.
    powershell = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run(
        [str(powershell), "-NoProfile", "-Command", script], capture_output=True, text=True
    )
    if result.returncode != 0:
        sys.exit(f"Could not create the shortcut:\n{result.stderr}")
    print(f"Created shortcut: {result.stdout.strip()}")
    print("Double-click it whenever you start fishing.")


if __name__ == "__main__":
    main()
