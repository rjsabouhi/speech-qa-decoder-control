"""Rebuild the exploratory review lists with the Python standard library."""
import csv
from collections import Counter
from pathlib import Path

ROOM_NAMES = {"office": "Office", "stair": "Stairwell", "hall": "Aula Carolina"}
DECODERS = ("default", "restricted", "zipformer")
CELLS = "ABCD"
FIELDS = ("room", "eligible", "default_flags", "restricted_flags", "both",
          "default_only", "restricted_only", "neither", "changed", "changed_pct")


def from_run(folder):
    """Read all three *_scores.csv files from a new FULL run. Preserve matching."""
    rooms = {}
    for room in ROOM_NAMES:
        pairs = {}
        with (Path(folder) / (room + "_scores.csv")).open(newline="") as stream:
            for row in csv.DictReader(stream):
                key = row["speaker"], row["prompt"]
                group = pairs.setdefault(key, {})
                position = (row["decoder"], row["cell"])
                if (row["room"] != room or position in group or row["exact"] not in ("0","1")
                        or position[0] not in DECODERS or position[1] not in CELLS):
                    raise ValueError("Duplicate or invalid score in " + room)
                group[position] = row["exact"]
        if len(pairs) != 2578 or len({s for s, _ in pairs}) != 54:
            raise ValueError("Expected a complete FULL run in " + room)
        if any(len(group) != 12 for group in pairs.values()):
            raise ValueError("Missing condition in " + room)
        rooms[room] = {k: "".join(group[d,c] for d in DECODERS for c in CELLS)
                       for k, group in pairs.items()}
    if not all(set(table) == set(rooms["office"]) for table in rooms.values()):
        raise ValueError("Unmatched prompts across rooms")
    return {room: list(table.values()) for room, table in rooms.items()}


def from_reference(path):
    """Read the anonymized exact-score projection shipped with the repository."""
    with Path(path).open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 2578 or len({r["speaker_index"] for r in rows}) != 54:
        raise ValueError("Incomplete reference data")
    return {room: [r[room] for r in rows] for room in ROOM_NAMES}


def queue_counts(rooms):
    """Count clip-level flags among jointly correct 1 m plain renders."""
    rows = []
    for room, label in ROOM_NAMES.items():
        flags = Counter()
        for bits in rooms[room]:
            if len(bits) != 12 or set(bits) - set("01"):
                raise ValueError("Expected 12 binary scores")
            # Each decoder has A B C D. Only A and B enter this follow-up.
            if bits[0] == bits[4] == "1":
                flags[bits[1] == "0", bits[5] == "0"] += 1
        both, neither = flags[True,True], flags[False,False]
        d, r = flags[True,False], flags[False,True]
        n = both + d + r + neither
        if not n:
            raise ValueError("No eligible pairs in " + room)
        rows.append((label, n, both+d, both+r, both, d, r, neither, d+r, f"{100*(d+r)/n:.1f}"))
    return rows


def write_queue(rows, path):
    with Path(path).open("w", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(rows)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="Directory of extracted FULL results")
    parser.add_argument("--out", type=Path, help="New CSV path for the review counts")
    args = parser.parse_args()
    ref = Path(__file__).resolve().parent / "reference"
    data = from_run(args.run) if args.run else from_reference(ref / "paired_scores.csv")
    rows = queue_counts(data)
    if args.out:
        if args.out.exists():
            raise FileExistsError(args.out)
        write_queue(rows, args.out)
    with (ref / "queue.csv").open(newline="") as stream:
        expected = list(csv.reader(stream))
    for row in rows:
        print(f"{row[0]:15} {row[8]:4} of {row[1]} changed status ({row[9]}%)")
    if [list(FIELDS)] + [list(map(str,row)) for row in rows] != expected:
        raise SystemExit("Counts differ from reference. Compare settings and scores before interpreting.")
    print("All review counts match reference/queue.csv.")
