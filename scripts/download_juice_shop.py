"""Downloader and unpacker for standalone OWASP Juice Shop on Windows."""

import os
from pathlib import Path
import urllib.request
import zipfile

DEST_DIR = Path(r"C:\Users\alosh\Desktop\DEPI GP\juice-shop")
ZIP_URL = "https://github.com/juice-shop/juice-shop/releases/download/v20.4.0/juice-shop-20.4.0_node22_win32_x64.zip"
ZIP_PATH = DEST_DIR.parent / "juice-shop-windows.zip"


def download_and_extract():
    DEST_DIR.parent.mkdir(parents=True, exist_ok=True)

    if (DEST_DIR / "juice-shop.exe").exists() or (DEST_DIR / "npm.cmd").exists():
        print(f"Juice Shop is already extracted at: {DEST_DIR}")
        return

    print(f"Downloading standalone Juice Shop package (~128MB) from GitHub...")
    print(f"URL: {ZIP_URL}")

    def progress(count, block_size, total_size):
        percent = int(count * block_size * 100 / total_size) if total_size > 0 else 0
        mb_down = count * block_size / (1024 * 1024)
        total_mb = total_size / (1024 * 1024)
        if count % 200 == 0:
            print(f"Progress: {percent}% ({mb_down:.1f} MB / {total_mb:.1f} MB)", flush=True)

    urllib.request.urlretrieve(ZIP_URL, str(ZIP_PATH), reporthook=progress)
    print("Download completed! Extracting archive...")

    DEST_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(str(ZIP_PATH), "r") as zf:
        zf.extractall(str(DEST_DIR))

    print(f"Successfully extracted Juice Shop to: {DEST_DIR}")
    if ZIP_PATH.exists():
        ZIP_PATH.unlink()
        print("Cleaned up temporary zip archive.")


if __name__ == "__main__":
    download_and_extract()
