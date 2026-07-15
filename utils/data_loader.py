import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def load_json(filename: str):
    """
    Loads a JSON file from the data/ folder and returns it as a
    Python object (dict/list). Centralizing this here means every
    test file loads data the same way — no repeated open()/json.load()
    boilerplate scattered around.
    """
    path = os.path.join(DATA_DIR, filename)
    with open(path, "r") as f:
        return json.load(f)