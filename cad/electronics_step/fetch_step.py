"""Fetch the STEP models that can be downloaded directly, and list the rest.

    python cad/electronics_step/fetch_step.py

Files land in this folder, which git ignores apart from this script and the README:
the models are under the makers' or GrabCAD's terms, so they are not committed.
The Fusion script (MantaMapperCAD) imports any it finds here in place of the
datasheet model. The list of parts and file names comes from
src/manta_mapper/electronics.py (PARTS).
"""

import io
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))

from manta_mapper.electronics import PARTS  # noqa: E402


def fetch_direct(file: str, url: str) -> bool:
    dest = HERE / file
    if dest.exists():
        print(f"  have {file}")
        return True
    print(f"  downloading {url}")
    try:
        data = urllib.request.urlopen(url, timeout=120).read()
    except Exception as e:  # network blocked, moved, ...
        print(f"  could not download ({e}); get it by hand from the link above")
        return False
    if url.endswith(".zip"):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            steps = [n for n in z.namelist() if n.lower().endswith((".step", ".stp"))]
            if not steps:
                print("  the zip has no STEP file in it")
                return False
            big = max(steps, key=lambda n: z.getinfo(n).file_size)
            dest.write_bytes(z.read(big))
    else:
        dest.write_bytes(data)
    print(f"  saved {file}")
    return True


def main() -> None:
    manual = []
    for p in PARTS.values():
        if not p.step:
            continue
        print(f"{p.label}:")
        if p.step.how == "direct":
            fetch_direct(p.step.file, p.step.where)
        elif (HERE / p.step.file).exists():
            print(f"  have {p.step.file}")
        else:
            manual.append(p)
            print(f"  by hand: pick a model at {p.step.where}\n  and save it here as {p.step.file}")
    if manual:
        print(f"\n{len(manual)} models to fetch by hand (GrabCAD needs a free account). Any you skip stay as the "
              "datasheet model, which already has the right size, mass and position.")


if __name__ == "__main__":
    main()
