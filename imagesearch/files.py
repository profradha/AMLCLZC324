"""Where everything lives, and how image files are found and read."""
from pathlib import Path

import cv2
import numpy as np

# The project folder. "pip install -e ." runs the code from there, so the
# commands find these folders whichever directory they are started in.
ROOT = Path(__file__).resolve().parent.parent
if not (ROOT / "pyproject.toml").exists():  # installed without -e
    ROOT = Path.cwd()

IMAGES = ROOT / "images"
QUERIES = ROOT / "queries"
RESULTS = ROOT / "results"
INDEX_FILE = ROOT / "index.npz"

EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp", ".tif", ".tiff"}


def list_files(folder):
    """Every file in a folder and its subfolders, except hidden ones."""
    return sorted(p for p in folder.rglob("*")
                  if p.is_file() and not p.name.startswith("."))


def list_images(folder):
    return [p for p in list_files(folder) if p.suffix.lower() in EXTENSIONS]


def read_image(path):
    """Load an image as a BGR array, or return None if it cannot be read."""
    data = np.fromfile(str(path), dtype="uint8")
    return cv2.imdecode(data, cv2.IMREAD_COLOR) if data.size else None


def find_query(name):
    """Find an image by name in queries/, then in images/, then as a path.

    The extension is optional and upper or lower case does not matter.
    Returns None if there is no such image.
    """
    wanted = name.lower()
    for folder in (QUERIES, IMAGES):
        images = list_images(folder)
        for key in (lambda p: p.relative_to(folder).as_posix(),
                    lambda p: p.name,
                    lambda p: p.stem):
            for path in images:
                if key(path).lower() == wanted:
                    return path
    path = Path(name).expanduser()
    return path if path.is_file() else None
