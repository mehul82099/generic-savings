#!/usr/bin/env python3
"""generic-savings - what the same prescription costs on the generic name.

You give it, per medicine, the price per unit you paid for the brand and
the price per unit of the generic with the same salt and strength, plus how
many units the course needs. It returns what each would cost, the saving,
and the list worth asking the doctor about. No dependencies, no network,
no medicine database, no clock reads.
"""

from __future__ import annotations

import argparse
import re
import sys

SMALL_SAVING_PCT = 10


class UserError(Exception):
    """Something the person running the tool can fix."""


MONEY_RE = re.compile(r"^\d+(\.\d{1,2})?$")
QTY_RE = re.compile(r"^\d+$")


def parse_money(text, what):
    value = (text or "").strip()
    if not MONEY_RE.match(value):
        raise UserError("error: %s needs a price like 145 or 32.50, got %r" % (what, text))
    whole, _, frac = value.partition(".")
    paise = int(whole) * 100 + int((frac + "00")[:2])
    if paise <= 0:
        raise UserError("error: %s must be more than zero, got %r" % (what, text))
    return paise


def parse_qty(text, what):
    value = (text or "").strip()
    if not QTY_RE.match(value) or int(value) <= 0:
        raise UserError("error: %s needs a whole number of units, got %r" % (what, text))
    return int(value)


def money(paise):
    return "Rs %d.%02d" % (paise // 100, paise % 100)


def plural(count, word, many=None):
    return "%d %s" % (count, word if count == 1 else (many or word + "s"))


def parse_item(spec):
    """NAME:BRAND_PER_UNIT:GENERIC_PER_UNIT:UNITS"""
    parts = spec.split(":")
    if len(parts) != 4:
        raise UserError(
            "error: --item needs NAME:BRAND:GENERIC:UNITS, got %r" % spec
        )
    name = parts[0].strip()
    if not name:
        raise UserError("error: an item needs a name, got %r" % spec)
    return {
        "name": name,
        "brand": parse_money(parts[1], "%s brand price" % name),
        "generic": parse_money(parts[2], "%s generic price" % name),
        "qty": parse_qty(parts[3], "%s units" % name),
    }


def item_numbers(item):
    brand_total = item["brand"] * item["qty"]
    generic_total = item["generic"] * item["qty"]
    saving = brand_total - generic_total
    share = 0 if brand_total == 0 else (saving * 100 + brand_total // 2) // brand_total
    return {
        "brand_total": brand_total,
        "generic_total": generic_total,
        "saving": saving,
        "share": share,
    }


def flag_for(item, numbers):
    if numbers["saving"] <= 0:
        return "NO SAVING"
    if numbers["share"] < SMALL_SAVING_PCT:
        return "SMALL SAVING"
    return ""


def build_report(items):
    rows = []
    for item in items:
        numbers = item_numbers(item)
        rows.append((numbers["saving"], item, numbers))
    rows.sort(key=lambda row: (-row[0], row[1]["name"]))
    lines = ["%s, biggest saving first" % plural(len(rows), "medicine", "medicines")]
    total_brand = total_generic = 0
    worth = 0
    for saving, item, numbers in rows:
        total_brand += numbers["brand_total"]
        total_generic += numbers["generic_total"]
        flag = flag_for(item, numbers)
        if saving > 0 and numbers["share"] >= SMALL_SAVING_PCT:
            worth += 1
        lines.append(
            "  %-22s %s: brand %s = %s, generic %s = %s, saving %s (%d%%)%s"
            % (
                item["name"][:22],
                plural(item["qty"], "unit"),
                money(item["brand"]),
                money(numbers["brand_total"]),
                money(item["generic"]),
                money(numbers["generic_total"]),
                money(numbers["saving"]),
                numbers["share"],
                ("  " + flag) if flag else "",
            )
        )
    total_saving = total_brand - total_generic
    share = 0 if total_brand == 0 else (total_saving * 100 + total_brand // 2) // total_brand
    lines.append(
        "brand total %s, generic total %s, saving %s (%d%%)"
        % (money(total_brand), money(total_generic), money(total_saving), share)
    )
    lines.append(
        "%s worth asking about (%s), %s with no or a small saving"
        % (
            plural(worth, "medicine", "medicines"),
            "saving of 10% or more",
            plural(len(rows) - worth, "medicine", "medicines"),
        )
    )
    return lines


def build_parser():
    parser = argparse.ArgumentParser(
        prog="generic-savings",
        description="What the same prescription costs on the generic name.",
    )
    parser.add_argument(
        "--item",
        action="append",
        default=[],
        metavar="NAME:BRAND:GENERIC:UNITS",
        help="one medicine: name, brand price per unit, generic price per unit, units in the course",
    )
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not args.item:
        parser.print_help(sys.stderr)
        return 2
    try:
        items = [parse_item(spec) for spec in args.item]
        for line in build_report(items):
            print(line)
    except UserError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
