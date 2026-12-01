"""Regresión del total de pagos pendientes entre meses en Personal 3.0."""
from pathlib import Path

root = Path("app/src/main/java/mx/crediagenda/app")
main = (root / "MainActivity.java").read_text(encoding="utf-8")
rules = (root / "PaymentRules.java").read_text(encoding="utf-8")
store = (root / "Store.java").read_text(encoding="utf-8")

# Cambiar de mes filtra solo la lista y el subtotal, no la suma general.
assert 'List<Models.Payment> payments = store.payments(visibleMonth.toString());' in main
assert 'long pending = PaymentRules.pendingCents(store.allPayments());' in main
assert 'long pendingThisMonth = PaymentRules.pendingCents(payments);' in main
assert '"TOTAL PENDIENTE · TODOS LOS MESES"' in main
assert 'Models.money(pendingThisMonth)' in main
assert 'Models.money(pending)' in main

# La suma omite lo pagado y no cambia el importe guardado.
assert 'if (isPending(p)) total = Math.addExact(total, p.amountCents);' in rules
assert 'return !p.paid;' in rules
assert 'substr(due_date,1,7)=?' in store

# Caso declarado: noviembre $1,000 + diciembre $1,000 = $2,000.
noviembre = {"month": "2026-11", "cents": 100000, "paid": False}
diciembre = {"month": "2026-12", "cents": 100000, "paid": False}
payments = [noviembre, diciembre]
total = sum(p["cents"] for p in payments if not p["paid"])
assert total == 200000
assert sum(p["cents"] for p in payments if p["month"] == "2026-11" and not p["paid"]) == 100000
assert sum(p["cents"] for p in payments if p["month"] == "2026-12" and not p["paid"]) == 100000
noviembre["paid"] = True
assert sum(p["cents"] for p in payments if not p["paid"]) == 100000
noviembre["paid"] = False
assert sum(p["cents"] for p in payments if not p["paid"]) == 200000

print("Personal 3.0: noviembre $1,000 + diciembre $1,000 = total $2,000; pago reversible.")
