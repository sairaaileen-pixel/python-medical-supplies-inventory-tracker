# Written Reflection

## Assumptions (Question, Assumption, Risk)

1. Assumption 1
   - **Question:** How many units left in stock count as "low stock" for each supply category?
   - **Assumption:** Stock is low when quantity is below the category limit (PPE: less than 20, Wound Care: less than 15, Medication: less than 15, Equipment: less than 10).
   - **Risk:** If a supply is used fast during busy clinic days, waiting until those numbers could leave too little time to restock—or set the bar too high and cause constant false alarms.
2. Assumption 2
   - **Question:** What should happen if a REMOVE line asks to take out more units than are currently on hand?
   - **Assumption:** Skip the line and print a warning so stock never goes below zero.
   - **Risk:** If the log happened because an earlier ADD was missed or miscounted, skipping the REMOVE could hide a real stock drop or leave the count slightly high.

## The 3+ edge cases you found and handled.

1. **Lowercase command (`add,Surgical Face Masks,5,PPE`):** The command is lowercase `"add"` instead of `"ADD"`. **Fixes the line** using `.upper()` on the command token so it processes as a normal `ADD` transaction for 5 Surgical Face Masks under `PPE`.

2. **Non-numeric quantity (`ADD,Saline Solution 500mL,five,Medication`):** The quantity field is `"five"` instead of an integer. `validate_line` catches `ValueError` in `int(...)`, **skips the line**, prints `SKIPPED - quantity is not a whole number: ADD,Saline Solution 500mL,five,Medication`, and returns `None`.

3. **Insufficient stock on removal (`REMOVE,Elastic Bandages,2`):** The line asks to remove `2` Elastic Bandages when `0` are available. `process_transactions` sees `quantity > existing.quantity`, **skips the line**, prints `SKIPPED - requested 2 Elastic Bandages, only 0 available: REMOVE,Elastic Bandages,2`, and leaves stock unchanged.

4. **Item never added (`REMOVE,Nonexistent Item Nobody Ever Added,3`):** The line tries to remove stock for a supply name not in `items`. `process_transactions` finds `None` from `find_item(items, name)`, **skips the line**, prints `SKIPPED - item was never added: REMOVE,Nonexistent Item Nobody Ever Added,3`, and does not add the item.

5. **Unknown or misspelled command (`ADDD,Blood Pressure Cuffs,5,Equipment`):** The command `"ADDD"` is not a valid operation. `validate_line` rejects it, **skips the line**, prints `SKIPPED - unknown or misspelled command: ADDD,Blood Pressure Cuffs,5,Equipment`, and returns `None`.

## Function scope

While writing `export_to_json`, I used `item.name` before any loop had created `item`, and Python raised `NameError: name 'item' is not defined`. A variable only exists in the scope where it is created. In the same way, `items = {}` inside `process_transactions` is separate from `items` at the bottom of my script, and the data only gets out through `return items`. If every variable were visible everywhere, any function could overwrite `items` or `quantity` mid-run and cause bugs that are hard to trace.

## Search complexity: linear scan vs. dict lookup


Items are stored in a `dict` (`items`) keyed by the normalized supply name (`name.strip().lower()`), with `HealthcareSupply` objects as values. `find_item` builds the same key and calls `items.get(key)`, which goes straight to the entry instead of scanning a list, so it is **O(1) on average**. If the inventory grew from about 25 items to 10,000, each lookup would take about the same time, while `print_summary` and `export_to_json` would still visit every item once (**O(n)**).

### Benchmark Results (5,000 Items, 5,000 Lookups)

To verify this scaling behavior empirically, I added `find_item_linear` (scanning `items.values()` in $O(n)$ time) alongside `find_item` (key lookup in $O(1)$ average time) and timed 5,000 lookups across 5,000 `HealthcareSupply` items using `time.perf_counter()`:

* **Run 1:** `find_item_linear` took **3,447.86 ms** vs. `find_item` at **2.36 ms**.
* **Run 2:** `find_item_linear` took **3,162.53 ms** vs. `find_item` at **2.62 ms**.

The measured runs confirm that key-based dictionary lookup stays in the low-millisecond range while scanning every entry takes over 1,000x longer as item count grows.


## AI-assisted edge-case discovery

**Prompt I would give an AI assistant:** "Here is my `validate_line` function: [code]. Each line is `COMMAND,item name,quantity,category`. Give me the bad lines it might not handle, and say what should happen for each one."

**How I would check its suggestions:** 
I would put the 5 lines into a small test file and run my script on it. If a line crashes the program or changes a quantity without printing a message, it's a real gap. If it gets skipped with a clear reason, my code already handles it.

## One real AI prompt, checked

```text
Here is my `validate_line` function: [if not line or not line.strip():
        print("SKIPPED - blank line")
        return None

    parts = line.split(",")
    command = parts[0].strip().upper()

    # ADD command

    if command == "ADD":
        if len(parts) != 4:
            print(f"SKIPPED - ADD requires 4 fields: {line}")
            return None
        name = parts[1].strip()
        category = parts[3].strip()
        if not name or not category:
            print(f"SKIPPED - missing supply name or category: {line}")
            return None
        try:
            quantity = int(parts[2].strip())
        except ValueError:
            print(f"SKIPPED - quantity is not a whole number: {line}")
            return None
        if quantity <= 0:
            print(f"SKIPPED - ADD quantity must be positive: {line}")
            return None
        return ("ADD", name, quantity, category)

    # REMOVE commad
    if command == "REMOVE":
        if len(parts) != 3:
            print(f"SKIPPED - REMOVE requires 3 fields: {line}")
            return None
        name = parts[1].strip()
        if not name:
            print(f"SKIPPED - missing supply name: {line}")
            return None
        try:
            quantity = int(parts[2].strip())
        except ValueError:
            print(f"SKIPPED - quantity is not a whole number: {line}")
            return None
        if quantity <= 0:
            print(f"SKIPPED - quantity must be positive: {line}")
            return None
        return ("REMOVE", name, quantity)
    
     # SEARCH command
    if command == "SEARCH":
        if len(parts) != 2 or not parts[1].strip():
            print(f"SKIPPED - SEARCH requires a supply name: {line}")
            return None
        return("SEARCH", parts[1].strip())

    print(f"SKIPPED - unknown or misspelled command: {line}")
    return None
    ]. Each line is `COMMAND,item name,quantity,category`. Give me 5 bad lines it might not handle, and say what should happen for each one."

```
- **Technique:** 
Task ("Write 12 tricky lines it might handle wrongly"), Context (the line format and my `validate_line` code), Output ("in a 3-column table"), and Tests and edge cases ("Act as a tester", plus the exclusions at the end, which push it away from cases I already handle).

- **What came back:** 
A table of 12 lines. Four of them were:

| Line | Expected behavior | Why it's tricky |
  |---|---|---|
  | `ADD,Surgical Gowns,15,ppe` | Accepted, but `ppe` isn't in `CATEGORY_THRESHOLDS` (it's case-sensitive), so it uses the default of 10 and doesn't show as low | With `PPE`, 15 would be under 20 and count as low stock. Lowercase changes the alert. |
  | `ADD,Face Shields,5,Equipment` | Accepted: stock goes up by 5, category stays PPE, no warning | The new category is quietly ignored for an existing item. |
  | `ADD,Face  Shields,5,PPE` (two spaces in the middle) | Accepted as a **new separate item** | `strip()` only removes spaces at the ends, not in the middle, so it makes a second item that looks almost identical. |
  | `SEARCH,Face Shields,PPE` | Skipped, but prints `"SEARCH requires a supply name"` | The name is there, so the error message is confusing—the real issue is too many fields. |

  (The other 8 rows were zero/negative quantities, a trailing comma, a comma in quotes, `+5`, `1_000`, removing all stock, and removing `0`.)

- **How I checked it:** 
I put the 12 lines in `test_lines.txt` after two setup `ADD` lines, ran my script on that file, and compared the output to the table. Then I switched back to the real data file and re-ran it (getting 23 skipped lines, 26 items, and Face Shields at 59).

- **What the check showed:** 
All 12 lines behaved just like the table predicted. Four rows pointed out real limits in my code: lowercase categories like `ppe` fall back to the default threshold, a new category on an existing item gets ignored, extra spaces inside a name create a duplicate entry, and `SEARCH` with extra fields gives a misleading message.