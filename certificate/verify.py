#!/usr/bin/env python3
"""Regenerate and independently check the finite records. Standard library only."""

import csv
import hashlib
import json
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from itertools import combinations, product, permutations, combinations_with_replacement
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXPECTED = HERE / "expected"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_csv(folder, name):
    with (folder / name).open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(source))


def checked_files(folder):
    """Verify the data manifest, including the set of filenames."""
    manifest = folder / "SHA256SUMS.txt"
    digests = {}
    for line in manifest.read_text(encoding="ascii").splitlines():
        digest, name = line.split("  ")
        require(Path(name).name == name and name not in digests, "Invalid manifest")
        digests[name] = digest
    actual = {f.name for f in folder.iterdir() if f.is_file()}
    require(actual == set(digests) | {manifest.name}, "Inconsistent file list")
    for name, digest in digests.items():
        data = (folder / name).read_bytes()
        require(hashlib.sha256(data).hexdigest() == digest, "Checksum mismatch: " + name)
    return actual


def regenerate(example):
    with tempfile.TemporaryDirectory() as directory:
        fresh = Path(directory)
        command = [sys.executable, str(HERE / "enumerate_layers.py"), str(fresh)]
        subprocess.run(command, check=True, stdout=subprocess.PIPE)
        check_endpoints(fresh)
        check_layers(fresh, example)
        check_witnesses(fresh, example)
        names = checked_files(EXPECTED)
        for name in ("results.json", "layers.csv", "endpoints.csv"):
            require((HERE / name).read_bytes() == (fresh / name).read_bytes(), name)
        require(checked_files(fresh) == names, "Regenerated file list differs")
        for name in sorted(names):
            require((fresh / name).read_bytes() == (EXPECTED / name).read_bytes(),
                    "Regenerated content differs: " + name)
    print("OK  Regenerated all eight data files and their manifest.")


def columns(rows):
    return tuple("".join(values) for values in zip(*rows))


def unique_profiles(code):
    """A type digit is a nonempty subset of the three generator indices."""
    frequency = Counter(
        "".join("1" if int(point) & subset else "0" for point in code)
        for subset in range(8)
    )
    return tuple(word for word, count in frequency.items() if count == 1)


def check_endpoints(folder):
    """Use integer masks for the group action and explicit eight-union tests."""
    orbits = Counter()
    for mask in range(1, 128):
        types = [x for x in range(1, 8) if mask & (1 << (x-1))]
        if {1, 2, 4} <= set(types):
            continue
        def rename(order):
            return "".join(sorted(str(sum(w for i, w in enumerate(order)
                                          if x & (1 << i))) for x in types))
        orbits[min(map(rename, permutations((1, 2, 4))))] += 1
    rows = read_csv(folder, "endpoints.csv")
    require({r["types"]: int(r["orbit"]) for r in rows} == orbits, "Type orbits")
    for row in rows:
        code = row["types"]
        cols = [sum(1 << i for i, t in enumerate(code) if int(t) & bit)
                for bit in (1, 2, 4)]
        def support(x):
            return "".join(str(i+1) for i in range(len(code)) if x & (1 << i)) or "-"
        def unions(a, b, c):
            return (0, a, b, c, a|b, a|c, b|c, a|b|c)
        targets = {x for x, n in Counter(unions(*cols)).items() if n == 1}
        require(",".join(map(support, cols)) == row["columns"], code)
        require(set(filter(None, row["unique_profiles"].split(","))) ==
                set(map(support, targets)), code)
        if 0 in cols:
            status = "empty"
        elif len(set(cols)) < 3:
            status = "equal"
        elif any(a == (b | c) for a,b,c in permutations(cols)):
            status = "union"
        else:
            answers = {g for g in combinations(range(1, 1 << len(code)), 3)
                       if targets.issubset(unions(*g))}
            answers.remove(tuple(sorted(cols)))
            require(len(answers)+1 == int(row["all_triples"]), code)
            nested = any(a & b == a for a,b in permutations(cols, 2))
            private = any(int(t) in (1, 2, 4) for t in code)
            status = "nested" if nested else ("keep" if private else "no_private")
            require((status == "keep") == (not answers), code)
            if answers:
                for field in ("new_alternative", "original_alternative"):
                    witness = tuple(sorted(sum(1 << (int(i)-1) for i in g)
                                           for g in row[field].split(",")))
                    require(witness in answers, code)
        # Check every decision, including all three elementary exclusions.
        require(status == row["status"], code)
    summary = json.loads((folder / "results.json").read_text())
    counts = Counter(r["status"] for r in rows)
    require(summary["dispositions"] == counts and summary["raw"] == sum(orbits.values())
            and summary["orbits"] == len(orbits)
            and summary["basic"] == sum(counts[k] for k in ("keep","nested","no_private"))
            and summary["families"] == [r["types"] for r in rows if r["status"]=="keep"],
            "Endpoint summary")
    print("OK  Independent orbit and explicit union checks agree on every endpoint.")


def by_rows(left, right):
    """Cross-check the prefix search by taking all products of allowed rows."""
    allowed_columns = set(unique_profiles(left))
    for rows in product(unique_profiles(right), repeat=len(left)):
        if all(c in allowed_columns for c in columns(rows)):
            yield rows


def legal_union(left, right, rows):
    """All generator rectangles contained in the support, without a core search."""
    ones = {(i, j) for i, row in enumerate(rows)
            for j, bit in enumerate(row) if bit == "1"}
    covered = set()
    selected = []
    for a, b in product((1, 2, 4), repeat=2):
        rectangle = {(i, j) for i, x in enumerate(left) if int(x) & a
                     for j, z in enumerate(right) if int(z) & b}
        if rectangle <= ones:
            covered.update(rectangle)
            selected.append("1")
        else:
            selected.append("0")
    holes = sorted([i + 1, j + 1] for i, j in ones - covered)
    return "".join(selected), holes


def relabel(rows, order):
    return tuple(rows[int(digit) - 1] for digit in order)


def check_layers(folder, example):
    records = read_csv(folder, "layers.csv")
    endpoints = read_csv(folder, "endpoints.csv")
    retained = [r["types"] for r in endpoints if r["status"] == "keep"]
    require(len(endpoints) == 31 and len(retained) == 6, "Endpoint count")
    bad = json.loads((folder / "obstructions.json").read_text(encoding="utf-8"))
    bad = {r["id"]: r for r in bad}
    by_pair = defaultdict(dict)
    for r in records:
        pair = r["left"], r["right"]
        matrix = tuple(r["matrix"].split("/"))
        require(matrix not in by_pair[pair], "Duplicate layer")
        by_pair[pair][matrix] = r
    pairs = {(x, z) for i, x in enumerate(retained) for z in retained[i:]}
    require(set(by_pair) == pairs, "Incorrect endpoint pairs")
    summary = json.loads((folder / "results.json").read_text())
    pair_rows = read_csv(folder, "pairs.csv")
    require(len(pair_rows) == len(pairs) == summary["pairs"] == 21, "Pair count")
    for row, (x,z) in zip(pair_rows, combinations_with_replacement(retained, 2)):
        group = by_pair[x,z]
        good = sum(int(r["core_count"]) for r in group.values())
        require(tuple(map(int, row.values())) == (retained.index(x)+1, retained.index(z)+1,
                len(group), good, len(group)-good), "Pair totals")
    require(len({r["layer_id"] for r in records}) == len(records), "Duplicate ID")
    found = set()
    for (x, z), layers in by_pair.items():
        require(set(by_rows(x, z)) == set(layers), "Different layer set " + x + "/" + z)
        for rows, r in layers.items():
            code, holes = legal_union(x, z, rows)
            key = r["layer_id"]
            require(int(r["weight"]) == sum(s.count("1") for s in rows), key)
            require(int(r["core_count"]) == int(not holes), key)
            if not holes:
                # Uniqueness of the core implies it contains every legal rectangle.
                require(code == r["core"], key)
                continue
            found.add(key)
            entry = bad[key]
            require(entry["uncovered"] == holes and len(holes) == 1, key)
            require(code == "".join(entry["allowed_core"]), key)
            require(bool(entry["orders_to_standard"]), key)
            for row_order, col_order in entry["orders_to_standard"]:
                aligned = columns(relabel(columns(relabel(rows, row_order)), col_order))
                require(list(aligned) == example["layers"]["0"], key)
                for family, order in ((x, row_order), (z, col_order)):
                    incidence = [format(int(d), "03b")[::-1] for d in family]
                    factors = columns(relabel(incidence, order))
                    require(sorted(factors) == sorted(example["ordered_generator_columns"]), key)
    require(found == set(bad) and len(found) == 4 and len(records) == 841, "Bad layers")
    require(summary["layers"] == dict(local=len(records), good=len(records)-len(found),
                                       bad=len(found)), "Layer summary")
    print("OK  Cartesian row products and legal rectangles agree on all 841 layers.")


def rectangle_masks(rows):
    """Bit i represents the i-th one of the input, in row-major order."""
    positions = {(i, j): k for k, (i, j) in enumerate(
        (i, j) for i, r in enumerate(rows) for j, b in enumerate(r) if b == "1"
    )}
    # A rectangle is a nonempty subset of the ones closed under row/column products.
    masks = []
    for m in range(1, 1 << len(positions)):
        xs, zs = set(), set()
        for (i, j), k in positions.items():
            if m & (1 << k):
                xs.add(i)
                zs.add(j)
        if len(xs) * len(zs) == bin(m).count("1"):
            masks.append(m)
    return (1 << len(positions)) - 1, masks


def cover_stats(rows):
    """Enumerate unordered rectangle combinations up to the required width."""
    target, masks = rectangle_masks(rows)
    for size in (0, 1, 2, 3):
        count = 0
        for family in combinations(masks, size):
            union = 0
            for m in family:
                union |= m
            count += union == target
        if count:
            return size, count
    raise ValueError("No cover at the claimed width")


def outer_unfoldings(first, second):
    return (tuple(a + b for a, b in zip(first, second)),
            tuple(a + b for a, b in zip(columns(first), columns(second))))


def check_witnesses(folder, example):
    a, b = example["layers"]["0"], example["layers"]["1"]
    labels = example["outer_labels"]
    codes = [labels[i] + y + labels[j] for y, m in example["layers"].items()
             for i, row in enumerate(m) for j, bit in enumerate(row) if bit == "1"]
    stored = (ROOT / "examples" / "extremal_tensor.txt").read_text(encoding="ascii").split()
    require(sorted(codes) == sorted(stored) and len(codes) == 13, "Five-bit code")
    left, right = outer_unfoldings(a, b)
    middle = ("".join(a), "".join(b))
    require([cover_stats(m) for m in (left, middle, right)] == [(3, 1), (2, 1), (3, 1)],
            "Unfolding ranks or multiplicities")
    require(all(len(rectangle_masks(m)[1]) == 67 for m in (left, right)),
            "Unexpected rectangle count")
    # Choose each pair of two-element allowed generator supports directly.
    extra = {}
    for r, s in product(example["ordered_generator_columns"], repeat=2):
        layer = tuple(s if v == "1" else "0000" for v in r)
        extra["/".join(layer)] = tuple(cover_stats(m)[1] for m in outer_unfoldings(a, layer))
    recorded = {r["extra"]: (int(r["X_count"]), int(r["Z_count"]))
                for r in read_csv(folder, "equality.csv")}
    require(extra == recorded and len(extra) == 9, "Equality table")
    require([k for k, v in extra.items() if v == (1, 1)] == ["/".join(b)], "Extremizer")
    print("OK  Direct rectangle subsets verify the three ranks and nine equality cases.")


def main():
    require(__debug__, "Run without -O")
    example = json.loads((ROOT / "examples" / "extremal_tensor.json").read_text(encoding="utf-8"))
    regenerate(example)
    print("PASS")


if __name__ == "__main__":
    main()
