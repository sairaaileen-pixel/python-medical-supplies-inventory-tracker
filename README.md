# Programming Fundamentals Project: Inventory Tracker

# Medical Supply Inventory Tracker

This is a Python command-line tool that helps a community health clinic keep track of supply counts, catch bad log lines, and spot what is running low.

## Business Scenario

Priya is the supply coordinator at a community health clinic. She needs to know what is running low in each category, because running out of gloves or gauze mid-appointment is a real problem. She also needs wrong log lines reported, not quietly applied to the counts. 

## What It Does

- Reads each `ADD`, `REMOVE`, and `SEARCH` line and checks the command, field count, and quantity.

- Cleans up lowercase commands and extra spaces around item names, and skips bad lines with a printed reason.

- Prints the full inventory summary, lists items strictly below their category threshold, and saves `inventory.json`.

## Findings

From running on the 430-line log:

- **23 lines skipped**, each with a printed reason:

  - 12 removals asking for more stock than was on hand
  - 3 quantities that weren't whole numbers
  - 2 blank lines
  - 2 removals for items that were never added
  - 4 more, one each: a misspelled command, extra fields, a `REMOVE` missing a quantity, and a `SEARCH` missing a name
- **26 items tracked.** `Face Shields` ended at 59.
- **2 items low on stock:** `Blood Pressure Cuffs` (0 on hand, limit 10) and `Elastic Bandages` (1 on hand, limit 15).

- **What stands out:** 10 of the 12 oversized removals came from just two items, `Elastic Bandages` and `Acetaminophen`. Those two may have missing restocks in the log and are worth double-checking on the shelf.

## Key Decisions

- **Class (`HealthcareSupply`):** Holds `name` (for looking up items), `quantity` (how much is on hand), and `category` (because Priya tracks low stock by category). I kept it to those three attributes since the log doesn't include other fields and she didn't ask for more.

- **Low-stock thresholds:** An item counts as low when its quantity is below its category limit: `PPE` at 20, `Wound Care` at 15, `Medication` at 15, `Equipment` at 10, and 10 for anything else. Normal removals in the log mostly fall between 1 and 10 units (aside from a clear 9999 typo), so each limit gives a buffer for typical use.

- **Oversized removals:** Skipped and printed rather than dropped to zero, so a bad line never changes a count behind Priya's back.

- **Lookups:** Items live in a `dict` keyed by `name.strip().lower()`, and `find_item` calls `items.get(key)`. That gives O(1) average lookup time, keeping runs fast even as the log gets bigger.

- **Known limits:** Category lookups are case-sensitive, passing a new category for an item that already exists is ignored without a warning, and extra spaces inside a name create a separate entry.

## How to Run It

From the top folder of the repo:

```bash
python3 analysis/inventory.py
```

It prints the summary and writes `inventory.json` in the same folder.

## Reflection

- A variable only exists where it is created. My `NameError` in `export_to_json` taught me that.

- Testing extra lines beyond the real log found gaps that the real run never showed.

- Next I would normalize category case, collapse spaces inside names, and warn when an existing item gets a different category. Full write-up: [analysis/REFLECTION.md](analysis/REFLECTION.md).