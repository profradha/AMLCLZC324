# AMLCLZC324: Image Search Engine

Give it a picture, and it finds the most similar pictures in `images/` by comparing
their colours.

## Set up

```bash
sudo dnf install git -y
git clone https://github.com/profradha/AMLCLZC324.git
cd AMLCLZC324
pip install -e .
```

## Use it

```bash
index
query cat-statue-query.jpg
```

`index` reads the collection, and `query` lists the best matches (lower score = more similar).
The matches are also saved as a picture in `results/`, and open in a window if you have a
desktop. Press any key to close it.

To use your own pictures, add them to `images/` (the collection) and `queries/` (the pictures
to search with), then run the same two commands.

## Credits

Based on [Hobbits and Histograms](https://pyimagesearch.com/2014/01/27/hobbits-and-histograms-a-how-to-guide-to-building-your-first-image-search-engine-in-python/)
by Adrian Rosebrock, PyImageSearch.
