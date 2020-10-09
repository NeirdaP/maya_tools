import os
import pprint


m = {}
path = r"E:\system\profiles\simonreynaud.SUPAMONKS\scripts\automonk\mel\am\ui"
for root, dirs, files in os.walk(path):
    sm = {}
    m['Folder: ' + os.path.basename(root)] = sm
    for f in files:
        sm['Script File: ' + os.path.basename(f)] = None
    # m = sm
    dirs.sort()

pprint.pprint(m)

help(os.walk)
