"""Build, save, load and search the index: the features of every image."""
import zipfile

import numpy as np

from .features import describe, distances
from .files import (EXTENSIONS, IMAGES, INDEX_FILE, list_files, list_images,
                    read_image)


class Index:
    def __init__(self, names, features, snapshot):
        self.names = names        # image names, relative to images/
        self.features = features  # one row of features per image
        self.snapshot = snapshot  # state of images/ when this was built

    def search(self, query_features, limit=10):
        """Return the closest images as (distance, name), best match first."""
        scores = distances(self.features, query_features)
        return sorted(zip(scores.tolist(), self.names))[:limit]


def take_snapshot():
    """Name, size and modification time of each image, to notice changes."""
    lines = []
    for path in list_images(IMAGES):
        stat = path.stat()
        name = path.relative_to(IMAGES).as_posix()
        lines.append("{}|{}|{}".format(name, stat.st_size, stat.st_mtime_ns))
    return lines


def build_index():
    """Describe every image in images/ and save the result."""
    snapshot = take_snapshot()
    names, features = [], []
    for path in list_files(IMAGES):
        name = path.relative_to(IMAGES).as_posix()
        if path.suffix.lower() not in EXTENSIONS:
            print("Skipped {}: not a supported image type".format(name))
            continue
        image = read_image(path)
        if image is None:
            print("Skipped {}: the file is damaged or not an image".format(name))
            continue
        names.append(name)
        features.append(describe(image))
    if not names:
        raise SystemExit("No images found. Add some to {}".format(IMAGES))
    np.savez(str(INDEX_FILE), names=names, features=features, snapshot=snapshot)
    print("Indexed {} images".format(len(names)))
    return Index(names, np.array(features), snapshot)


def load_index():
    """Load the saved index, rebuilding it if it is missing or out of date."""
    try:
        with np.load(str(INDEX_FILE)) as data:
            index = Index(data["names"].tolist(), data["features"],
                          data["snapshot"].tolist())
        if index.snapshot == take_snapshot():
            return index
        print("The images folder has changed, updating the index...")
    except FileNotFoundError:
        print("No index yet, creating it...")
    except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile):
        print("The index file is damaged, creating it again...")
    return build_index()
