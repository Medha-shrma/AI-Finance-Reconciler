import csv
import os
import random
from datetime import datetime, timedelta

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

CUSTOMERS = [
    "Aarav Mehta", "Priya Sharma", "Rohan Gupta", "Sneha Iyer", "Karan Malhotra",
    "Ananya Rao", "Vikram Nair", "Ishita Desai", "Aditya Kapoor", "Neha Joshi",
    "Rahul Verma", "Divya Menon", "Sanjay Patel", "Pooja Reddy", "Arjun Singh"
]


def generate_synthetic_data(data_dir=None, seed=42):
    if data_dir is None:
        data_dir = os.path.join(SCRIPT_DIR, "data")
    os.makedirs(data_dir, exist_ok=True)

    if seed is not None:
        random.seed(seed)

    N_CLEAN_MATCHES = 60          # exact matches, no issues
    N_FUZZY_AMOUNT = 8            # amount off by a few rupees (partial refund / fee)
    N_FUZZY_DATE = 7              # bank settled 1-2 days after order date
    N_FUZZY_REF = 6               # reference number has a typo/truncation
    N_ORPHAN_ORDERS = 5           # order exists, payment never came in (failed/pending)
    N_ORPHAN_BANK = 5             # bank credit exists, no matching order (e.g. stray transfer)
    N_DUPLICATE_BANK = 4          # bank accidentally shows the same credit twice

    base_date = datetime(2026, 7, 1)

    def rand_date(offset_days_max=45):
        return base_date + timedelta(days=random.randint(0, offset_days_max))

    def rand_ref():
        return "UTR" + "".join(random.choice("0123456789") for _ in range(9))

    def typo(ref):
        ref = list(ref)
        idx = random.randint(3, len(ref) - 1)
        ref[idx] = random.choice("0123456789")
        return "".join(ref)[:-1] if random.random() < 0.4 else "".join(ref)

    orders = []
    bank = []
    order_id_counter = 1000
    bank_id_counter = 5000

    # 1. Clean exact matches
    for _ in range(N_CLEAN_MATCHES):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        order_id_counter += 1
        bank_id_counter += 1
        orders.append({
            "order_id": f"ORD{order_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "customer": cust, "payment_ref": ref, "status": "paid"
        })
        bank.append({
            "txn_id": f"TXN{bank_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "utr": ref, "narration": f"NEFT/{ref}/{cust.upper()}"
        })

    # 2. Amount mismatch (partial refund / gateway fee deducted)
    for _ in range(N_FUZZY_AMOUNT):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        order_id_counter += 1
        bank_id_counter += 1
        diff = round(random.uniform(2, 45), 2)
        orders.append({
            "order_id": f"ORD{order_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "customer": cust, "payment_ref": ref, "status": "paid"
        })
        bank.append({
            "txn_id": f"TXN{bank_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": round(amt - diff, 2), "utr": ref, "narration": f"NEFT/{ref}/{cust.upper()}"
        })

    # 3. Date mismatch (bank settles 1-2 days later)
    for _ in range(N_FUZZY_DATE):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        order_id_counter += 1
        bank_id_counter += 1
        settle_delay = random.choice([1, 2])
        orders.append({
            "order_id": f"ORD{order_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "customer": cust, "payment_ref": ref, "status": "paid"
        })
        bank.append({
            "txn_id": f"TXN{bank_id_counter}", "date": (d + timedelta(days=settle_delay)).strftime("%Y-%m-%d"),
            "amount": amt, "utr": ref, "narration": f"NEFT/{ref}/{cust.upper()}"
        })

    # 4. Reference number typo/truncation
    for _ in range(N_FUZZY_REF):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        order_id_counter += 1
        bank_id_counter += 1
        orders.append({
            "order_id": f"ORD{order_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "customer": cust, "payment_ref": ref, "status": "paid"
        })
        bank.append({
            "txn_id": f"TXN{bank_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "utr": typo(ref), "narration": f"NEFT/{typo(ref)}/{cust.upper()}"
        })

    # 5. Orphan orders (no payment ever came in - failed/pending)
    for _ in range(N_ORPHAN_ORDERS):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        order_id_counter += 1
        orders.append({
            "order_id": f"ORD{order_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "customer": cust, "payment_ref": ref, "status": "pending"
        })

    # 6. Orphan bank credits (stray transfer, refund reversal, no matching order)
    for _ in range(N_ORPHAN_BANK):
        d = rand_date()
        amt = round(random.uniform(299, 24999), 2)
        ref = rand_ref()
        cust = random.choice(CUSTOMERS)
        bank_id_counter += 1
        bank.append({
            "txn_id": f"TXN{bank_id_counter}", "date": d.strftime("%Y-%m-%d"),
            "amount": amt, "utr": ref, "narration": f"NEFT/{ref}/{cust.upper()} (unmatched credit)"
        })

    # 7. Duplicate bank entries (same credit logged twice by mistake)
    for _ in range(N_DUPLICATE_BANK):
        src = random.choice(bank[:N_CLEAN_MATCHES])
        bank_id_counter += 1
        dup = dict(src)
        dup["txn_id"] = f"TXN{bank_id_counter}"
        bank.append(dup)

    random.shuffle(orders)
    random.shuffle(bank)

    orders_file = os.path.join(data_dir, "orders.csv")
    bank_file = os.path.join(data_dir, "bank_statement.csv")

    with open(orders_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["order_id", "date", "amount", "customer", "payment_ref", "status"])
        w.writeheader()
        w.writerows(orders)

    with open(bank_file, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["txn_id", "date", "amount", "utr", "narration"])
        w.writeheader()
        w.writerows(bank)

    return {
        "orders_count": len(orders),
        "bank_count": len(bank),
        "breakdown": {
            "clean_matches": N_CLEAN_MATCHES,
            "fuzzy_amount": N_FUZZY_AMOUNT,
            "fuzzy_date": N_FUZZY_DATE,
            "fuzzy_ref": N_FUZZY_REF,
            "orphan_orders": N_ORPHAN_ORDERS,
            "orphan_bank": N_ORPHAN_BANK,
            "duplicate_bank": N_DUPLICATE_BANK
        }
    }


if __name__ == "__main__":
    res = generate_synthetic_data()
    print(f"Generated {res['orders_count']} orders and {res['bank_count']} bank transactions.")
