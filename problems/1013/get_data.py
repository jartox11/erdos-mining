"""Downloads the 80 triangle-free 5-chromatic graphs on 22 vertices from House of Graphs into data/
and checks the SHA-256 of the file used in this work. The list is not ours (J. Goedgebeur, House of
Graphs), so it is linked here instead of being copied into the repository. Standard library only."""
import hashlib, os, urllib.request
URL = 'https://houseofgraphs.org/data/kchromatic/5chromatic/tf_graphs_22v_5chrom.g6'
SHA = 'ec4358eaeb681842b09e73a8c7ea8bdc9779ab08852661d2975af767727419ab'
raw = urllib.request.urlopen(urllib.request.Request(URL, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read()
got = hashlib.sha256(raw).hexdigest()
assert got == SHA, 'the file differs from the one used here: ' + got
os.makedirs('data', exist_ok=True)
with open('data/tf_graphs_22v_5chrom.g6', 'wb') as f: f.write(raw)
print('OK:', len(raw.split()), 'graphs, sha256', got)
