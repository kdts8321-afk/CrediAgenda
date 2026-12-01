"""Regresión de UI 3.0: saldo en rojo y botón pagado en verde.

Se comprueba el código generado después de aplicar todos los parches, sin
necesidad de alterar una base de datos o sus pagos existentes.
"""
from pathlib import Path

root = Path("app/src/main/java/mx/crediagenda/app")
main = (root / "MainActivity.java").read_text(encoding="utf-8")
rules = (root / "PaymentRules.java").read_text(encoding="utf-8")

# El texto y el importe comparten el color rojo cuando el pago no está liquidado.
assert '? "Saldo pendiente: " + Models.money(p.amountCents)' in main
assert ': "✓ Ya pagado · Sin saldo"' in main
assert 'p.paid ? 13 : 16, p.paid ? GREEN : RED, true)' in main

# Después de pagar, el mismo botón aparece verde y no dice "Pendiente".
assert 'button(p.paid ? "✓  Pagado" : "✓  Ya pagué"' in main
assert 'toggle.setTextColor(WHITE)' in main
assert 'toggle.setBackground(outlined(GREEN, GREEN))' in main

# Revertir requiere confirmación; solo afecta la bandera y la fecha real de pago.
assert '.setTitle("Deshacer pago")' in main
assert '.setNegativeButton("Cancelar", null)' in main
assert '.setPositiveButton("Deshacer pago", (dialog, which) -> togglePayment(p))' in main
assert 'p.paid = !p.paid;' in main
assert 'p.paidDate = p.paid ? LocalDate.now().toString() : null;' in main
assert 'if (isPending(p)) total = Math.addExact(total, p.amountCents);' in rules

print("Personal 3.0: saldo pendiente rojo; botón verde Pagado; reversión confirmada.")
