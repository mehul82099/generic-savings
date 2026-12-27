import io
import unittest
from contextlib import redirect_stderr, redirect_stdout

import generic_savings as gs


class Case(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            try:
                code = gs.main(list(args))
            except SystemExit as exc:
                code = exc.code if isinstance(exc.code, int) else 2
        return code, out.getvalue(), err.getvalue()


class TestParsing(Case):
    def test_item_parsed(self):
        item = gs.parse_item("Metformin 500:4.20:1.10:60")
        self.assertEqual(item["name"], "Metformin 500")
        self.assertEqual(item["brand"], 420)
        self.assertEqual(item["generic"], 110)
        self.assertEqual(item["qty"], 60)

    def test_wrong_parts(self):
        with self.assertRaises(gs.UserError) as caught:
            gs.parse_item("Metformin:4.20:1.10")
        self.assertIn("NAME:BRAND:GENERIC:UNITS", str(caught.exception))

    def test_blank_name(self):
        with self.assertRaises(gs.UserError):
            gs.parse_item(":4.20:1.10:60")

    def test_bad_price(self):
        with self.assertRaises(gs.UserError) as caught:
            gs.parse_item("X:4.2.0:1.10:60")
        self.assertIn("needs a price", str(caught.exception))

    def test_zero_price(self):
        with self.assertRaises(gs.UserError) as caught:
            gs.parse_item("X:0:1.10:60")
        self.assertIn("more than zero", str(caught.exception))

    def test_bad_units(self):
        with self.assertRaises(gs.UserError) as caught:
            gs.parse_item("X:4.20:1.10:0")
        self.assertIn("whole number of units", str(caught.exception))

    def test_no_items(self):
        code, out, err = self.run_cli()
        self.assertEqual(code, 2)
        self.assertIn("--item", err)


class TestReport(Case):
    def test_single_item_line(self):
        code, out, err = self.run_cli("--item", "Atorvastatin 10:12.50:3.40:30")
        self.assertEqual(code, 0)
        self.assertEqual(err, "")
        self.assertEqual(
            out,
            "1 medicine, biggest saving first\n"
            "  Atorvastatin 10        30 units: brand Rs 12.50 = Rs 375.00, generic Rs 3.40 = Rs 102.00, saving Rs 273.00 (73%)\n"
            "brand total Rs 375.00, generic total Rs 102.00, saving Rs 273.00 (73%)\n"
            "1 medicine worth asking about (saving of 10% or more), 0 medicines with no or a small saving\n",
        )

    def test_sorted_by_saving(self):
        _, out, _ = self.run_cli(
            "--item", "Metformin 500:4.20:1.10:60",
            "--item", "Atorvastatin 10:12.50:3.40:30",
        )
        lines = out.strip().splitlines()
        self.assertIn("Atorvastatin 10", lines[1])
        self.assertIn("Metformin 500", lines[2])

    def test_small_saving_flagged(self):
        _, out, _ = self.run_cli("--item", "Vitamin D3 sachet:38.00:36.00:4")
        self.assertIn("SMALL SAVING", out)
        self.assertIn("0 medicines worth asking about (saving of 10% or more), 1 medicine with no or a small saving", out)

    def test_no_saving_flagged(self):
        _, out, _ = self.run_cli("--item", "Dolo 650:2.00:2.40:15")
        self.assertIn("saving Rs -6.00 (-20%)", out)
        self.assertIn("NO SAVING", out)

    def test_totals(self):
        _, out, _ = self.run_cli(
            "--item", "Metformin 500:4.20:1.10:60",
            "--item", "Pantoprazole 40:9.80:2.60:30",
        )
        self.assertIn("brand total Rs 546.00, generic total Rs 144.00, saving Rs 402.00 (74%)", out)

    def test_money_format(self):
        self.assertEqual(gs.money(5), "Rs 0.05")
        self.assertEqual(gs.money(27300), "Rs 273.00")


if __name__ == "__main__":
    unittest.main()
