"""The two commands: "index" and "query"."""
import argparse

from .display import has_screen, make_picture, save_picture, show_picture
from .features import describe
from .files import QUERIES, find_query, list_images, read_image
from .index import build_index, load_index


def index_command():
    argparse.ArgumentParser(
        prog="index", description="Index every image in the images folder."
    ).parse_args()
    build_index()


def query_command():
    parser = argparse.ArgumentParser(
        prog="query", description="Show the images most similar to this one.")
    parser.add_argument("imagename", nargs="?",
                        help="an image in the queries folder, e.g. cat-statue-query.jpg")
    name = parser.parse_args().imagename

    if name is None:
        raise SystemExit("Usage: query imagename\n" + available_queries())
    path = find_query(name)
    if path is None:
        raise SystemExit("There is no image called '{}'.\n{}".format(
            name, available_queries()))
    image = read_image(path)
    if image is None:
        raise SystemExit("Cannot read '{}': the file is damaged or not a "
                         "supported image".format(path))

    matches = load_index().search(describe(image))

    print("Images most similar to {} (lower score = more similar):".format(path.name))
    for rank, (score, match) in enumerate(matches, start=1):
        print("{:>3}. {}  {:.3f}".format(rank, match, score))

    picture = make_picture(image, path.name, matches)
    print("Picture saved to {}".format(save_picture(picture, path)))
    if has_screen():
        print("Press any key in the picture window to close it.")
        show_picture(picture)


def available_queries():
    names = [p.relative_to(QUERIES).as_posix() for p in list_images(QUERIES)]
    if not names:
        return "The queries folder is empty. Add an image to {}".format(QUERIES)
    return "Images in the queries folder:\n  " + "\n  ".join(names)
