import sys
import json
import time
from reader import read_invoice
from checks import check_invoice

start = time.time()

invoice = read_invoice(sys.argv[1])
print(json.dumps(invoice.model_dump(), indent=2, ensure_ascii=False))
print("Seconds:", round(time.time() - start, 1))

problems = check_invoice(invoice)
if problems:
    print("PROBLEMS FOUND:")
    for p in problems:
        print(" -", p)
else:
    print("No problems found.")