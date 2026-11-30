"""
Command-line inventory tracker -- you choose the scenario.

See ../PROJECT_OVERVIEW.md to pick your stakeholder and data file. Design your own
class for one inventory item, based on what *your* stakeholder needs.
There's no single right set of attributes, and that's on purpose.

Run it from your repo's top folder (not from inside this folder):
    python3 starter/inventory.py
Before your final push you'll rename this folder to analysis/.
"""
import json

CATEGORY_THRESHOLDS = {
    "PPE": 20,
    "Wound Care": 15,
    "Medication": 15,
    "Equipment": 10,
}

class HealthcareSupply:

    """Represents a medical supply item, its current stock, and its category."""
    

    def __init__(self, name, quantity, category):
        """Store name, quantity, and category for a supply item."""
       
        self.name = name
        self.quantity = quantity
        self.category = category



    def is_low_stock(self):
       """Return True when item quantity is below its category threshold."""    
       limit = CATEGORY_THRESHOLDS.get(self.category, 10)
       return self.quantity < limit

    def stock_status_message(self):
        """Return a readable stock alert or availability message for this item."""
        limit = CATEGORY_THRESHOLDS.get(self.category, 10)
        if self.is_low_stock():
            return (
                f"Low stock: only {self.quantity} {self.name} available "
                f"(threshold: {limit})"
            )
        return f"{self.quantity} {self.name} available"
        

def read_batch_file(filepath):
    """Reads the batch file and returns a list of lines."""
    lines = []
    with open(filepath, "r", encoding="utf-8") as f:
       for line in f.read().splitlines():
               lines.append(line) 
    return lines


def validate_line(line):
    """Return a parsed tuple for valid ADD, REMOVE, or SEARCH lines, or print a skip reason and return None."""

    if not line or not line.strip():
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
    

def process_transactions(lines):
    """Apply every valid line to the inventory and return a dict."""
    
    items = {}
    for line in lines:
        parsed = validate_line(line)
        if parsed is None:
            continue

        command = parsed[0]
        if command == "ADD":
            _, name, quantity, category = parsed
            existing = find_item(items, name)
            if existing is not None:
                existing.quantity += quantity
            else:
                items[name.strip().lower()] = HealthcareSupply(name, quantity, category)

        elif command == "REMOVE":
            _, name, quantity = parsed
            existing = find_item(items, name)
            if existing is None:
                print(f"SKIPPED - item was never added: {line}")
                continue
            if quantity > existing.quantity:
                print(f"SKIPPED - requested {quantity} {existing.name}, "
                    f"only {existing.quantity} available: {line}")

                continue
            existing.quantity -= quantity

        elif command == "SEARCH":
            _, name = parsed
            existing = find_item(items, name)
            if existing is not None:
                print(f"SEARCH - {existing.stock_status_message()}")
            else:
                print(f"SEARCH - '{name}' not found")

    return items


def find_item(items, name):
    """Return the matching HealthcareSupply object from items, or None if not found."""
    key = name.strip().lower()
    return items.get(key)


def export_to_json(items, filepath="inventory.json"):
    """Serialize inventory items to a formatted JSON file at filepath."""

    serialized_items = [
        {
            "name" : item.name,
            "quantity": item.quantity,
            "category": item.category,

        }
        for item in items.values()
    ] 

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(serialized_items, f, indent=2)


def print_summary(items):
    """Print every item, then a separate low-stock list grouped by category."""
    print("\n--- Inventory Summary ---")
    if not items:
        print("No items in inventory.")
        return

    for item in items.values():
        print(f"- {item.name} ({item.category}): {item.quantity}")

    low_stock_items = [item for item in items.values() if item.is_low_stock()]
    print("\n--- Low Stock Alert ---")
    if not low_stock_items:
        print("No low-stock items.")
    else:
        for item in low_stock_items:
            print(f"- {item.stock_status_message()}")

lines = read_batch_file("data/healthcare_transactions.txt")
items = process_transactions(lines)
print_summary(items)
export_to_json(items)
