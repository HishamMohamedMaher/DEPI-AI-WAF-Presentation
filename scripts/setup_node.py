"""Download portable Node.js v22 runtime for Windows."""

from pathlib import Path
import shutil
import urllib.request
import zipfile

NODE_DIR = Path(r"C:\Users\alosh\Desktop\DEPI GP\nodejs")
ZIP_URL = "https://nodejs.org/dist/v22.11.0/node-v22.11.0-win-x64.zip"
ZIP_PATH = NODE_DIR.parent / "node-portable.zip"


def setup():
    if NODE_DIR.exists():
        shutil.rmtree(NODE_DIR, ignore_errors=True)

    print("Downloading portable Node.js v22 (~33MB)...")
    urllib.request.urlretrieve(ZIP_URL, str(ZIP_PATH))
    print("Download completed! Extracting...")

    with zipfile.ZipFile(str(ZIP_PATH), "r") as zf:
        zf.extractall(str(NODE_DIR.parent))

    extracted = NODE_DIR.parent / "node-v22.11.0-win-x64"
    if extracted.exists():
        extracted.rename(NODE_DIR)

    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
    print("Node.js v22 setup successful at:", NODE_DIR / "node.exe")


if __name__ == "__main__":
    setup()
