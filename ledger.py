from pathlib import Path
import json

# save ledger
def save_ledger(ledger, filename):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(ledger, file)
        
# load ledger
def load_ledger(filename):
    if Path(filename).exists():
            with open(filename, "r", encoding="utf-8") as file:
                return json.load(file)
    else: return {} #starts empty and record adds everytime soemthing is written