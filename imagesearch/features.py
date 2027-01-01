"""Describe an image as numbers, and measure how different two images are."""
import cv2
import numpy as np

BINS = 8  # per colour channel, so each image becomes 8 x 8 x 8 = 512 numbers


def describe(image):
    """Return the image's colour histogram.

    It counts how many pixels fall into each of the 512 colour ranges, then
    normalizes the counts so that the size of the image does not matter.
    """
    histogram = cv2.calcHist([image], [0, 1, 2], None, [BINS] * 3,
                             [0, 256, 0, 256, 0, 256])
    return cv2.normalize(histogram, None).flatten()


def distances(features, query):
    """Chi-squared distance from the query to each row of features.

    0 means identical colours; a larger number means less similar.
    """
    return 0.5 * np.sum((features - query) ** 2 / (features + query + 1e-10),
                        axis=1)
