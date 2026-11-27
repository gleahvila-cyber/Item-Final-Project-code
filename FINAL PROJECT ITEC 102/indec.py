"""
KAINAN - Restaurant Ordering & Billing System
ITEC 102 - Fundamentals of Programming | Final Project
Console-based | Storage: JSON files (data/) + text receipts (receipts/)
"""
import json
import os
import sys
from datetime import datetime

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass
os.system("")  # enables ANSI colors on Windows terminals

# ---------- CONFIG ----------
DATA_DIR, RECEIPT_DIR = "data", "receipts"
MENU_FILE = os.path.join(DATA_DIR, "menu.json")
ORDERS_FILE = os.path.join(DATA_DIR, "orders.json")
VAT_RATE, LOW_STOCK, W = 0.12, 5, 64
PROMO_CODE, PROMO_RATE, SENIOR_RATE = "KAINAN10", 0.10, 0.20

# ---------- COLORS ----------
R, B, DIM = "\033[0m", "\033[1m", "\033[2m"
GOLD, RED, GRN, CY = "\033[38;5;214m", "\033[38;5;203m", "\033[38;5;114m", "\033[38;5;80m"

DEFAULT_MENU = [
    {"id": "M01", "name": "Chicken Adobo", "category": "Mains", "price": 120.0, "stock": 20},
    {"id": "M02", "name": "Sinigang na Baboy", "category": "Mains", "price": 150.0, "stock": 15},
    {"id": "M03", "name": "Garlic Rice", "category": "Sides", "price": 35.0, "stock": 40},
    {"id": "M04", "name": "Halo-Halo", "category": "Dessert", "price": 85.0, "stock": 12},
    {"id": "M05", "name": "Iced Calamansi", "category": "Drinks", "price": 45.0, "stock": 30},
]


# ---------- UI HELPERS ----------
def peso(x):
    return f"₱{x:,.2f}"


def clear():
    os.system("cls" if os.name == "nt" else "clear")


def banner():
    clear()
    print(f"{GOLD}{B}")
    print("  ╔" + "═" * (W - 4) + "╗")
    print("  ║" + "K A I N A N".center(W - 4) + "║")
    print("  ║" + "Restaurant Ordering & Billing System".center(W - 4) + "║")
    print("  ╚" + "═" * (W - 4) + "╝" + R)
    print(f"{DIM}{datetime.now():%A, %B %d, %Y  •  %I:%M %p}{R}\n")


def title(text):
    print(f"\n{CY}{B}━━ {text.upper()} " + "━" * (W - len(text) - 4) + R)


def ok(msg):
    print(f"{GRN}✔ {msg}{R}")


def err(msg):
    print(f"{RED}✘ {msg}{R}")


def pause():
    input(f"\n{DIM}Press Enter to return to the dashboard...{R}")


def ask_str(prompt, required=True):
    while True:
        v = input(f"{GOLD}›{R} {prompt}: ").strip()
        if v or not required:
            return v
        err("This field cannot be empty.")


def ask_num(prompt, cast=int, lo=None, hi=None):

    while True:
        raw = input(f"{GOLD}›{R} {prompt}: ").strip()
        try:
            n = cast(raw)
        except ValueError:
            err(f"Please enter a valid {'whole number' if cast is int else 'amount'}.")
            continue
        if (lo is not None and n < lo) or (hi is not None and n > hi):
            err(f"Value must be between {lo} and {hi if hi is not None else '∞'}.")
            continue
        return n


def confirm(prompt):
    return input(f"{GOLD}›{R} {prompt} (y/n): ").strip().lower() == "y"


# ---------- FILE HANDLING ----------
def load(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def save(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


menu = load(MENU_FILE, None)
if menu is None:
    menu = DEFAULT_MENU
    save(MENU_FILE, menu)
orders = load(ORDERS_FILE, [])


def find_item(item_id):
    for it in menu:
        if it["id"] == item_id.upper():
            return it
    return None


def find_order(order_id):
    for o in orders:
        if o["order_id"] == order_id.upper():
            return o
    return None


# ---------- MENU CRUD ----------
def show_menu(items=None):
    items = menu if items is None else items
    if not items:
        err("No menu items to display.")
        return
    print(f"{B}{'ID':<6}{'DISH':<24}{'CATEGORY':<11}{'PRICE':>10}{'STOCK':>8}{R}")
    print("─" * W)
    for it in sorted(items, key=lambda x: x["id"]):
        warn = RED if it["stock"] <= LOW_STOCK else ""
        print(f"{it['id']:<6}{it['name']:<24}{it['category']:<11}{peso(it['price']):>10}"
             f"{warn}{it['stock']:>8}{R}")


def add_item():
    title("Add Menu Item")
    while True:
        item_id = ask_str("Item ID (e.g. M06)").upper()
        if find_item(item_id):
            err("That ID already exists.")
        else:
            break
    name = ask_str("Dish name")
    if any(it["name"].lower() == name.lower() for it in menu):
        return err("A dish with that name already exists.")
    cat = ask_str("Category")
    price = ask_num("Price", float, 0.01)
    stock = ask_num("Initial stock", int, 0)
    menu.append({"id": item_id, "name": name, "category": cat, "price": price, "stock": stock})
    save(MENU_FILE, menu)
    ok(f"{name} added to the menu.")


def search_item():
    title("Search Menu")
    kw = ask_str("Keyword (ID, name, or category)").lower()
    hits = [i for i in menu if kw in i["id"].lower() or kw in i["name"].lower() or kw in i["category"].lower()]
    show_menu(hits) if hits else err("No matching items found.")


def update_item():
    title("Update Menu Item")
    show_menu()
    it = find_item(ask_str("\nItem ID to update"))
    if not it:
        return err("Item not found.")
    print("1) Name   2) Category   3) Price   4) Stock")
    c = ask_num("Field to change", int, 1, 4)
    if c == 1:
        it["name"] = ask_str("New name")
    elif c == 2:
        it["category"] = ask_str("New category")
    elif c == 3:
        it["price"] = ask_num("New price", float, 0.01)
    else:
        it["stock"] = ask_num("New stock", int, 0)
    save(MENU_FILE, menu)
    ok("Item updated.")


def delete_item():
    title("Delete Menu Item")
    show_menu()
    it = find_item(ask_str("\nItem ID to delete"))
    if not it:
        return err("Item not found.")
    if confirm(f"Delete '{it['name']}'?"):
        menu.remove(it)
        save(MENU_FILE, menu)
        ok("Item deleted.")
    else:
        print("Cancelled.")


def menu_management():
    while True:
        banner()
        title("Menu Management")
        print("  [1] View all   [2] Add   [3] Search   [4] Update   [5] Delete   [0] Back")
        c = ask_num("Choice", int, 0, 5)
        if c == 0:
            return
        [lambda: (title("Menu"), show_menu()), add_item, search_item, update_item, delete_item][c - 1]()
        pause()


# ---------- ORDERS & BILLING ----------
def next_order_id():
    return f"ORD-{len(orders) + 1:04d}"


def compute_bill(cart, discount_rate):
    subtotal = sum(i["price"] * i["qty"] for i in cart)
    discount = round(subtotal * discount_rate, 2)
    vat = round((subtotal - discount) * VAT_RATE, 2)
    return subtotal, discount, vat, round(subtotal - discount + vat, 2)


def build_receipt(o):
    line = "=" * 40
    out = [line, "K A I N A N".center(40), "Official Receipt".center(40), line,
           f"Order : {o['order_id']}", f"Date  : {o['date']}", f"Guest : {o['customer']}", "-" * 40]
    for i in o["items"]:
        out.append(f"{i['qty']}x {i['name']:<22}{i['price'] * i['qty']:>13,.2f}")
    out += ["-" * 40, f"{'Subtotal':<26}{o['subtotal']:>14,.2f}",
            f"{'Discount (' + o['discount_type'] + ')':<26}{-o['discount']:>14,.2f}",
            f"{'VAT 12%':<26}{o['vat']:>14,.2f}", f"{'TOTAL':<26}{o['total']:>14,.2f}",
            f"{'Cash':<26}{o['paid']:>14,.2f}", f"{'Change':<26}{o['change']:>14,.2f}",
            line, "Salamat po! Balik kayo ulit!".center(40), line]
    return "\n".join(out)


def place_order():
    title("New Order")
    available = [i for i in menu if i["stock"] > 0]
    if not available:
        return err("Nothing is in stock.")
    customer = ask_str("Guest / table name")
    cart = []
    while True:
        banner()
        title(f"Order for {customer}")
        show_menu(available)
        if cart:
            print(f"\n{B}Cart:{R} " + ", ".join(f"{c['qty']}x {c['name']}" for c in cart))
        code = ask_str("\nItem ID to add (or 'done')").lower()
        if code == "done":
            break
        it = find_item(code)
        if not it:
            err("Item not found.")
            continue
        in_cart = sum(c["qty"] for c in cart if c["id"] == it["id"])
        left = it["stock"] - in_cart
        if left <= 0:
            err("No more stock for that item.")
            continue
        qty = ask_num(f"Quantity (max {left})", int, 1, left)
        for c in cart:
            if c["id"] == it["id"]:
                c["qty"] += qty
                break
        else:
            cart.append({"id": it["id"], "name": it["name"], "price": it["price"], "qty": qty})
        ok("Added to cart.")
    if not cart:
        return err("Order cancelled: cart is empty.")

    print("\nDiscount: [1] None  [2] Senior/PWD 20%  [3] Promo code")
    d = ask_num("Choice", int, 1, 3)
    rate, dtype = 0.0, "None"
    if d == 2:
        rate, dtype = SENIOR_RATE, "Senior/PWD"
    elif d == 3:
        if ask_str("Promo code").upper() == PROMO_CODE:
            rate, dtype = PROMO_RATE, "Promo"
        else:
            err("Invalid promo code. No discount applied.")

    sub, disc, vat, total = compute_bill(cart, rate)
    title("Bill Summary")
    print(f"Subtotal {peso(sub):>20}\nDiscount {peso(-disc):>20}\nVAT 12%  {peso(vat):>20}")
    print(f"{GOLD}{B}TOTAL    {peso(total):>20}{R}")
    paid = ask_num("Cash received", float, 0)
    while paid < total:
        err(f"Insufficient. Still short by {peso(total - paid)}.")
        paid = ask_num("Cash received", float, 0)

    order = {"order_id": next_order_id(), "date": f"{datetime.now():%Y-%m-%d %H:%M}",
             "customer": customer, "items": cart, "subtotal": sub, "discount": disc,
             "discount_type": dtype, "vat": vat, "total": total, "paid": paid,
             "change": round(paid - total, 2), "status": "Paid"}
    for c in cart:  # stock-out
        find_item(c["id"])["stock"] -= c["qty"]
    orders.append(order)
    save(ORDERS_FILE, orders)
    save(MENU_FILE, menu)
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    text = build_receipt(order)
    with open(os.path.join(RECEIPT_DIR, f"{order['order_id']}.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    print(f"\n{GRN}{text}{R}")
    ok(f"Receipt saved to {RECEIPT_DIR}/{order['order_id']}.txt")


def view_orders():
    title("Order History")
    if not orders:
        return err("No orders yet.")
    print(f"{B}{'ORDER':<10}{'DATE':<18}{'GUEST':<16}{'TOTAL':>12}  STATUS{R}")
    print("─" * W)
    for o in orders:
        print(f"{o['order_id']:<10}{o['date']:<18}{o['customer'][:14]:<16}{peso(o['total']):>12}  {o['status']}")
    code = ask_str("\nOrder ID to reprint receipt (Enter to skip)", required=False)
    if code:
        o = find_order(code)
        print(f"\n{build_receipt(o)}" if o else "")
        if not o:
            err("Order not found.")


def void_order():
    title("Void Order")
    o = find_order(ask_str("Order ID to void"))
    if not o:
        return err("Order not found.")
    if o["status"] == "Voided":
        return err("Order is already voided.")
    if confirm(f"Void {o['order_id']} ({peso(o['total'])})?"):
        for c in o["items"]:  # restock
            it = find_item(c["id"])
            if it:
                it["stock"] += c["qty"]
        o["status"] = "Voided"
        save(ORDERS_FILE, orders)
        save(MENU_FILE, menu)
        ok("Order voided and stock restored.")


def orders_menu():
    while True:
        banner()
        title("Orders & Billing")
        print("  [1] New order   [2] Order history / receipts   [3] Void order   [0] Back")
        c = ask_num("Choice", int, 0, 3)
        if c == 0:
            return
        [place_order, view_orders, void_order][c - 1]()
        pause()


# ---------- INVENTORY & REPORTS ----------
def stock_monitor():
    title("Low-Stock Monitor")
    low = [i for i in menu if i["stock"] <= LOW_STOCK]
    if low:
        print(f"{RED}⚠ {len(low)} item(s) at or below {LOW_STOCK} units:{R}")
        show_menu(low)
    else:
        ok("All items are sufficiently stocked.")
    if low and confirm("\nRestock an item now?"):
        it = find_item(ask_str("Item ID"))
        if it:
            it["stock"] += ask_num("Units to add", int, 1)
            save(MENU_FILE, menu)
            ok(f"{it['name']} now has {it['stock']} in stock.")
        else:
            err("Item not found.")


def sales_report():
    title("Sales Report")
    paid = [o for o in orders if o["status"] == "Paid"]
    if not paid:
        return err("No paid orders yet.")
    revenue = sum(o["total"] for o in paid)
    sold = {}
    for o in paid:
        for i in o["items"]:
            sold[i["name"]] = sold.get(i["name"], 0) + i["qty"]
    print(f"Paid orders     : {len(paid)}")
    print(f"Total revenue   : {GOLD}{B}{peso(revenue)}{R}")
    print(f"Average order   : {peso(revenue / len(paid))}")
    print(f"Discounts given : {peso(sum(o['discount'] for o in paid))}")
    print(f"\n{B}Best sellers{R}")
    top = max(sold.values())
    for name, q in sorted(sold.items(), key=lambda x: -x[1]):
        print(f"  {name:<22}{'█' * max(1, round(q / top * 20)):<21}{q}")


# ---------- MAIN DASHBOARD ----------
def dashboard():
    low = sum(1 for i in menu if i["stock"] <= LOW_STOCK)
    paid = [o for o in orders if o["status"] == "Paid"]
    print(f"{DIM}Dishes: {len(menu)}  │  Orders: {len(orders)}  │  "
          f"Revenue: {peso(sum(o['total'] for o in paid))}  │  "
          f"{RED if low else GRN}Low stock: {low}{R}")
    title("Main Dashboard")
    print("  [1] 🍽  Menu Management")
    print("  [2] 🧾  Orders & Billing")
    print("  [3] 📦  Low-Stock Monitor")
    print("  [4] 📊  Sales Report")
    print("  [0] 🚪  Exit")


def main():
    while True:
        banner()
        dashboard()
        c = ask_num("Choice", int, 0, 4)
        if c == 0:
            print(f"\n{GOLD}Salamat! All records saved. Goodbye.{R}\n")
            return
        if c == 1:
            menu_management()
        elif c == 2:
            orders_menu()
        else:
            banner()
            (stock_monitor if c == 3 else sales_report)()
            pause()


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print(f"\n{GOLD}Session ended. Records are saved.{R}")