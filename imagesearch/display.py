"""Draw the query and its matches as one picture, then save and show it."""
import os
import sys

import cv2
import numpy as np

from .files import IMAGES, RESULTS, read_image

COLUMNS = 5
WIDTH, HEIGHT, CAPTION = 250, 165, 30  # size of one tile, in pixels
WHITE, BLACK = (255, 255, 255), (0, 0, 0)


def make_tile(image, caption):
    """Shrink or enlarge an image of any size to fit a captioned tile."""
    tile = np.full((HEIGHT + CAPTION, WIDTH, 3), 255, dtype="uint8")
    scale = min((WIDTH - 10) / image.shape[1], (HEIGHT - 10) / image.shape[0])
    w = max(1, round(image.shape[1] * scale))
    h = max(1, round(image.shape[0] * scale))
    x, y = (WIDTH - w) // 2, (HEIGHT - h) // 2
    tile[y:y + h, x:x + w] = cv2.resize(image, (w, h),
                                        interpolation=cv2.INTER_AREA)
    if len(caption) > 36:
        caption = caption[:33] + "..."
    cv2.putText(tile, caption, (6, HEIGHT + 18), cv2.FONT_HERSHEY_SIMPLEX,
                0.42, BLACK, 1, cv2.LINE_AA)
    return tile


def make_picture(query_image, query_name, matches):
    """The query on the first row, and the matches in order below it."""
    tiles = [make_tile(query_image, "Query: " + query_name)]
    blank = np.full_like(tiles[0], 255)
    tiles += [blank] * (COLUMNS - 1)
    for rank, (_, name) in enumerate(matches, start=1):
        tiles.append(make_tile(read_image(IMAGES / name),
                               "{}. {}".format(rank, name)))
    tiles += [blank] * (-len(tiles) % COLUMNS)
    return cv2.vconcat([cv2.hconcat(tiles[i:i + COLUMNS])
                        for i in range(0, len(tiles), COLUMNS)])


def save_picture(picture, query_path):
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / "{}-results.png".format(query_path.stem)
    cv2.imencode(".png", picture)[1].tofile(str(path))
    return path


def has_screen():
    """False on a Linux machine without a desktop."""
    return not sys.platform.startswith("linux") or bool(os.environ.get("DISPLAY"))


def show_picture(picture):
    """Open a window and wait until a key is pressed or it is closed."""
    title = "Similar images"
    cv2.imshow(title, picture)
    while cv2.waitKey(100) == -1 and is_open(title):
        pass
    cv2.destroyAllWindows()


def is_open(title):
    try:
        return cv2.getWindowProperty(title, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:  # some versions of OpenCV raise this for a closed window
        return False
