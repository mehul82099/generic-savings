# generic-savings

What the same prescription costs on the generic name: per medicine, what the brand costs for the course, what the generic with the same salt and strength costs, and the list worth asking the doctor about.

One Python file, no dependencies, no network, no medicine database, no state, and no clock reads.

## The problem

Razorpay's Fix My Itch list carries two of these in **HealthTech**: "Why do branded drugs dominate prescriptions despite equivalent, cheaper generic alternatives?", itch score 76, and "Why do medicine prices vary wildly across pharmacy chains?", itch score 91. Checked on the live list on **2026-12-27** (`razorpay.com/m/fix-my-itch`, ALL PROBLEMS, HealthTech filter).

The list is curated by Razorpay from what people submitted. The scores are theirs, not a demand survey, and this repo does not claim the problem is big or that anyone asked for this tool.

The price of the same salt can differ by five times between the brand a prescription is written on and a generic on the same shelf. This tool does that comparison for the medicines you were actually prescribed, using prices you type in, and it prints the number you would take to the doctor: what the course costs on each name.

## What it does

```
python3 generic_savings.py --item "NAME:BRAND:GENERIC:UNITS" [--item ...]
```

Each `--item` is one medicine: the name, the brand's price **per unit** (tablet, capsule, sachet), the generic's price per unit, and how many units the course needs. Repeat `--item` for each medicine on the prescription.

Nothing else: no medicine database, no salt lookup, no substitution advice, no prices fetched, nothing stored.

## Quick start

```
$ python3 generic_savings.py --item "Metformin 500:4.20:1.10:60" --item "Atorvastatin 10:12.50:3.40:30" --item "Pantoprazole 40:9.80:2.60:30" --item "Vitamin D3 sachet:38.00:36.00:4"
4 medicines, biggest saving first
  Atorvastatin 10        30 units: brand Rs 12.50 = Rs 375.00, generic Rs 3.40 = Rs 102.00, saving Rs 273.00 (73%)
  Pantoprazole 40        30 units: brand Rs 9.80 = Rs 294.00, generic Rs 2.60 = Rs 78.00, saving Rs 216.00 (73%)
  Metformin 500          60 units: brand Rs 4.20 = Rs 252.00, generic Rs 1.10 = Rs 66.00, saving Rs 186.00 (74%)
  Vitamin D3 sachet      4 units: brand Rs 38.00 = Rs 152.00, generic Rs 36.00 = Rs 144.00, saving Rs 8.00 (5%)  SMALL SAVING
brand total Rs 1073.00, generic total Rs 390.00, saving Rs 683.00 (64%)
3 medicines worth asking about (saving of 10% or more), 1 medicine with no or a small saving
```

## What the numbers mean

- **Brand total** = brand price per unit x units. **Generic total** = the same for the generic.
- **Saving** = brand total - generic total, in rupees, with its share of the brand total.
- Sorted by the biggest saving first, because that is the order worth acting on.
- `SMALL SAVING` marks a medicine where the generic is under 10% cheaper. `NO SAVING` marks one where it is not cheaper at all; the saving line then shows a negative number rather than hiding it.
- The footer counts how many medicines have a saving of 10% or more, and how many do not.

## Limits

- **It does not check that the two products are the same medicine.** Same salt, same strength and same dosage form is your doctor's or pharmacist's call, not this tool's. It only does the arithmetic on the prices you give it.
- No substitution advice and no legal position on substituting. In India a pharmacist may only substitute within the rules that apply to your prescription; this tool does not touch that question.
- Prices are yours, per unit, as printed on the pack or the bill. A strip of 15 priced as a strip will be wrong by a factor of 15.
- It does not model GST, pharmacy discounts, trade schemes, or the difference between MRP and what a shop actually charges.
- One run, no state, nothing written. There is no history and no file to lose.
- Python 3.9 or newer. No third-party packages.

## Landscape, checked 2026-12-27

None of these were used, tested or compared; they are what a search for this problem turns up, so that nobody mistakes this repo for the only option.

- **Online pharmacies and price comparison sites** in India, which list brands with prices and, in some cases, generic alternatives.
- **Jan Aushadhi stores and their price lists**, which publish generic prices.
- **Doctor- and pharmacist-facing substitution guidance**, which is a clinical and legal question rather than an arithmetic one.

Those give you a catalogue to search. This repo takes the prescription you already have and prints one page of arithmetic, offline, with no account.

## Tests

```
python -m unittest -v
```

13 tests, standard library only. They cover parsing an item, the wrong number of fields, a blank name, a bad price, a zero price, bad units, no items at all, the single-item output line, sorting by saving, the small-saving and no-saving flags, the totals line and money formatting.

CI runs the same suite on ubuntu-24.04 and windows-latest with Python 3.9 and 3.13.

## License

MIT. Copyright (c) 2026 Mehul Jhabak.
