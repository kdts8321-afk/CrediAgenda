"""Personal 3.0: saldo pendiente rojo y confirmación de pago verde.

Se aplica después de upgrade_export_30.py. No modifica importes,
estados ni el esquema de datos ya almacenados.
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
    '            p.paid ? 13 : 16, p.paid ? GREEN : INK, true);',
    '            p.paid ? 13 : 16, p.paid ? GREEN : RED, true);',
    "Texto e importe pendientes en rojo",
)

swap(
    '            Button toggle = button(p.paid ? "↺  Pendiente" : "✓  Ya pagué", false, v -> togglePayment(p));',
    '''            Button toggle = button(p.paid ? "✓  Pagado" : "✓  Ya pagué", false, v -> {
                if (!p.paid) {
                    togglePayment(p);
                    return;
                }
                // Se puede revertir un pago sin mostrar "Pendiente" en el botón verde.
                new AlertDialog.Builder(this)
                    .setTitle("Deshacer pago")
                    .setMessage("¿Quieres volver a marcar este saldo como pendiente?")
                    .setNegativeButton("Cancelar", null)
                    .setPositiveButton("Deshacer pago", (dialog, which) -> togglePayment(p))
                    .show();
            });
            if (p.paid) {
                toggle.setTextColor(WHITE);
                toggle.setBackground(outlined(GREEN, GREEN));
            }''',
    "Botón verde y confirmación para deshacer",
)

path.write_text(source, encoding="utf-8")
print("Personal 3.0: saldo pendiente rojo y botón Pagado verde con reversión confirmada.")
