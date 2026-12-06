#!/usr/bin/env python3
"""Entry for make.fun "Sum up 5 December's world news in one image".

Produces /output/entry.png, a single-page picture summing up the world's
news of Saturday 5 December 2026: six leading stories and a markets strip.
build_image.py in this repository draws the picture with Pillow; this
program runs that module with the working directory set to the output
folder, so the image is rendered fresh on each run. Deterministic, no
network, no bundled image data.

Run: python3 main.py
"""
import os
import sys


def main():
    repo = os.path.dirname(os.path.abspath(__file__))
    if repo not in sys.path:
        sys.path.insert(0, repo)
    target = "/output"
    try:
        os.makedirs(target, exist_ok=True)
    except OSError:
        target = os.path.join(repo, "output")
        os.makedirs(target, exist_ok=True)
    os.chdir(target)
    import build_image  # noqa: E402  (draws the picture and saves entry.png here)
    print("wrote " + os.path.join(target, "entry.png"))


if __name__ == "__main__":
    main()
