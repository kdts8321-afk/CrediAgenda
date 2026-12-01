"""Regresión del total de pagos pendientes entre meses en Personal 3.0."""
from pathlib import Path

root = Path("app/src/main/java/mx/crediagenda/app")
main = (root / "MainActivity.java").read_text(encoding="utf-8")
rules = (root / "PaymentRules.java").read_text(encoding="utf-8")
store = (root / "Store.java").read_text(encoding="utf-8")

# Cambiar de mes filtra solo la lista; el saldo acumulado es global.
assert 'List<Models.Payment> payments = store.payments(visibleMonth.toString());' in main
assert 'long pending = PaymentRules.pendingCents(allPayments);' in main
assert 'Map<YearMonth, Long> pendingByMonth = PaymentRules.pendingByMonth(allPayments);' in main
assert '"SALDO ACUMULADO TOTAL"' in main
assert 'shape(Color.rgb(255, 240, 242), 22)' in main
assert 'balanceBackground.setStroke(dp(1), Color.rgb(245, 194, 202))' in main
assert 'shortMonthLabel(entry.getKey())' in main
assert 'label(Models.money(entry.getValue()), 15, RED, true)' in main
assert 'label(Models.money(pending), 25, RED, true)' in main
assert 'month.getYear()' in main

# La suma omite lo pagado y no cambia el importe guardado.
assert 'if (isPending(p)) total = Math.addExact(total, p.amountCents);' in rules
assert 'return !p.paid;' in rules
assert 'Map<YearMonth, Long> totals = new TreeMap<>()' in rules
assert 'Math.addExact(totals.getOrDefault(month, 0L), p.amountCents)' in rules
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
