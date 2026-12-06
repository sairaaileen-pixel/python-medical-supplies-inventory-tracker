


import json

CATEGORY_THRESHOLDS = {
    "PPE": 25,
    "Wound Care": 30,
    "Medication": 25,
    "Equipment": 20,
}

class Supplies:

    """Represents a medical supply item, its current stock, and its category."""
    

    def __init__(self, name, quantity, category):
        """Store name, quantity, and category for a supply item."""
        self.name = name
        self.quantity = quantity
        self.category = category

    def limit(self):
        """Return the low-stock threshold for this item's category."""
        return CATEGORY_THRESHOLDS.get(self.category, 10)        

    def is_low_stock(self):
        """Return True when item quantity is below its category threshold."""    
        return self.quantity < self.limit()

    def shortfall(self):
        """Return how many units are needed to reach the threshold, or 0."""
        return max(0, self.limit() - self.quantity)

    def stock_status_message(self):
        """Return a readable stock alert or availability message for this item."""
        if self.quantity == 0:
            return (
                f"Out of stock: 0 {self.name} ({self.category}) available "
                f"(threshold: {self.limit()})"  
            )    
        if self.is_low_stock():
            return (
                f"Low stock: only {self.quantity} {self.name} ({self.category}) "
                f"available (threshold: {self.limit()})"
            )
        return f"{self.quantity} {self.name} ({self.category}) available"
    
    def remove_stock(self, amount):
        """Remove stock if enough is available, returning True or False."""
        if amount > self.quantity:
            return False
        self.quantity -= amount
        return True    

        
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

    # ADD command.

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

    # REMOVE command.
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
    
     # SEARCH command.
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
                items[name.strip().lower()] = Supplies(name, quantity, category)

        elif command == "REMOVE":
            _, name, quantity = parsed
            existing = find_item(items, name)
            if existing is None:
                print(f"SKIPPED - item was never added: {line}")
                continue

            if not existing.remove_stock(quantity):
               print(f"SKIPPED - requested {quantity} {existing.name}, "
                     f"only {existing.quantity} available: {line}")
               continue  

        elif command == "SEARCH":
            _, name = parsed
            existing = find_item(items, name)
            if existing is not None:
                print(f"SEARCH - {existing.stock_status_message()}")
            else:
                print(f"SEARCH - '{name}' not found")

    return items


def find_item(items, name):
    """Return the matching Supplies item by scanning all values (O(n))."""
    key = name.strip().lower()
    return items.get(key)

def find_item_linear(items, name):
    """Return the matching HealthcareSupply item by scanning all values (O(n))."""
    target = name.strip().lower()
    for item in items.values():
        if item.name.strip().lower() == target:
            return item
    return None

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
    """Print every item, then separate low-stock and out-of-stock lists."""
    print("\n--- Inventory Summary ---")
    if not items:
        print("No items in inventory.")
        return

    for item in items.values():
        print(f"- {item.name} ({item.category}): {item.quantity}")

    out_of_stock = [item for item in items.values() if item.quantity == 0]
    low_stock_items = [
        item for item in items.values()
        if item.is_low_stock() and item.quantity > 0
    ]

    print("\n--- Out of Stock Alert ---")
    if not out_of_stock:
        print("No items are out of stock.")
    else:
        for item in out_of_stock:
            print(f"- {item.stock_status_message()}")

    print("\n--- Low Stock Alert ---")
    if not low_stock_items:
        print("No low-stock items.")
    else:
        for item in low_stock_items:
            print(f"- {item.stock_status_message()}")
            
if __name__ == "__main__":
    lines = read_batch_file("data/healthcare_transactions.txt")
    items = process_transactions(lines)
    print_summary(items)
    export_to_json(items)
