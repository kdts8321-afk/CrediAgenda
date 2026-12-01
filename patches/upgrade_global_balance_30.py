"""Personal 3.0: total pendiente global separado del subtotal mensual.

El selector de mes sigue filtrando la lista de pagos. El total principal suma
todos los importes no pagados, aunque correspondan a meses diferentes.
"""
from pathlib import Path

path = Path("app/src/main/java/mx/crediagenda/app/MainActivity.java")
source = path.read_text(encoding="utf-8")


def swap(before, after, label):
    global source
    count = source.count(before)
    if count != 1:
        raise RuntimeError(f"{label}: se esperaba 1 aparición, se encontraron {count}")
    source = source.replace(before, after, 1)


swap(
    '''        long pending = PaymentRules.pendingCents(payments);
        for (Models.Payment p : payments) if (p.paid) paidCount++;''',
    '''        long pending = PaymentRules.pendingCents(store.allPayments());
        long pendingThisMonth = PaymentRules.pendingCents(payments);
        for (Models.Payment p : payments) if (p.paid) paidCount++;''',
    "Suma global y subtotal del mes",
)

swap(
    '''        hero.addView(label("TOTAL PENDIENTE", 12, Color.rgb(216, 221, 255), true));
        hero.addView(label(Models.money(pending), 29, WHITE, true), margins(-1, -2, 9, 10));''',
    '''        hero.addView(label("TOTAL PENDIENTE · TODOS LOS MESES", 12, Color.rgb(216, 221, 255), true));
        hero.addView(label(Models.money(pending), 29, WHITE, true), margins(-1, -2, 9, 10));
        hero.addView(label("Pendiente de " + monthLabel(visibleMonth) + ": " +
                Models.money(pendingThisMonth), 14, WHITE, true), margins(-1, -2, 5, 8));''',
    "Total general identificado y subtotal del mes visible",
)

path.write_text(source, encoding="utf-8")
print("Personal 3.0: total general acumulado entre meses y subtotal del mes seleccionado.")
