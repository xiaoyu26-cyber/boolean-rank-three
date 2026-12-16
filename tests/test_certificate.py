"""Regression tests for conventions used in the article and both solvers."""

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "certificate"))
import enumerate_layers as generate
import verify


class CoverTests(unittest.TestCase):
    def check_both(self, matrix, answer):
        self.assertEqual(verify.cover_stats(matrix), answer)
        result = generate.all_covers(matrix)
        self.assertEqual((result["rank"], result["count"]), answer)

    def test_nonmaximal_rectangles_matter(self):
        # Two disjoint covers and one overlapping cover, unordered.
        self.check_both(("11", "10"), (2, 3))

    def test_zero_width_and_zero_padding(self):
        self.check_both(("00", "00"), (0, 1))
        self.check_both(("111", "111", "000"), (1, 1))
        self.check_both(("110", "100", "000"), (2, 3))

    def test_singletons_and_full_choice(self):
        self.assertEqual(set(verify.unique_profiles("1256")),
                         {"0000", "1010", "0101", "0011", "1011", "0111"})
        self.assertNotIn("1111", verify.unique_profiles("1256"))

    def test_obstruction_and_aligned_order(self):
        rows = ("0101", "1010", "0101", "1011")
        self.assertEqual(verify.legal_union("1256", "1256", rows)[1], [[4, 4]])
        self.assertEqual(generate.reorder(rows, "3412", "3412"), generate.M0)
        self.assertNotIn(generate.M0, generate.cores(
            generate.transpose(generate.standard), generate.transpose(generate.standard)
        ))

    def test_endpoint_generators(self):
        # The three double types admit an alternative. P1 does not.
        self.assertEqual(len(generate.generator_solutions(generate.incidence("356"))), 2)
        self.assertEqual(len(generate.generator_solutions(generate.incidence("1256"))), 1)

    def test_checksum_detects_edit(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            item = root / "record.txt"
            item.write_bytes(b"original")
            digest = hashlib.sha256(item.read_bytes()).hexdigest()
            (root / "SHA256SUMS.txt").write_bytes((digest + "  record.txt\n").encode())
            verify.checked_files(root)
            item.write_bytes(b"edited")
            with self.assertRaisesRegex(ValueError, "Checksum mismatch"):
                verify.checked_files(root)


if __name__ == "__main__":
    unittest.main()


class IndependentChecks(unittest.TestCase):
    def test_reject_changed_endpoint(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            data = (verify.EXPECTED / "endpoints.csv").read_bytes()
            (root / "endpoints.csv").write_bytes(data.replace(b",nested,", b",keep,", 1))
            with self.assertRaises(ValueError):
                verify.check_endpoints(root)

    def test_direct_tucker(self):
        import json
        data = json.loads((verify.EXPECTED / "basic.json").read_text())
        for key in ("324", "423"):
            item = data[key]
            self.assertEqual(generate.tucker(item["U"], item["W"], item["V"], item["core"]),
                             (generate.M0, generate.M1))

    def test_nonempty_destination(self):
        import subprocess
        with tempfile.TemporaryDirectory() as d:
            marker = Path(d) / "keep"
            marker.write_text("original")
            result = subprocess.run([sys.executable, generate.__file__, d], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(marker.read_text(), "original")
            self.assertEqual(list(Path(d).iterdir()), [marker])

    def test_printed_obstructions(self):
        import json
        source = (verify.ROOT / "paper/sections/certificate.tex").read_text()
        for item in json.loads((verify.EXPECTED / "obstructions.json").read_text()):
            label = item["id"][-3:]
            matrix = "/".join(item["matrix"])
            i, j = item["uncovered"][0]
            a, b = item["orders_to_standard"][0]
            self.assertIn(f"{label} & \\file{{{matrix}}} & $({i},{j})$ & {a} & {b}", source)
