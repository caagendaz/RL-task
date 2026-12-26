#!/usr/bin/env python3
"""build_gap30.py <data_dir> <key.json> [local_dir]   data_dir gets the four films of ../colony-pics with a picture every 30 minutes (archive minutes 500 to 680) and a point in each
start and end cell. The pictures are unaltered. The key is the ancestor in the published human-corrected tracks, with the three corrections of ../colony-pics/build.py."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, '..', 'colony-screen')]
from build_variant import main

if __name__ == '__main__': main(sys.argv[3] if len(sys.argv) > 3 else '', sys.argv[1], sys.argv[2], 'gap30')
