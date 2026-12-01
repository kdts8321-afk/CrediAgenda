"""Personal 3.0: burbuja de saldo acumulado, con desglose por mes y total.

Se muestran solo los importes pendientes, agrupados cronológicamente por mes
y año. Cambiar el mes visible no altera este total ni los registros guardados.
"""
from pathlib import Path

path = Path("app/src/main/java/mx/crediagenda/app/MainActivity.java")
source = path.read_text(encoding="utf-8")
rules_path = Path("app/src/main/java/mx/crediagenda/app/PaymentRules.java")
rules = rules_path.read_text(encoding="utf-8")


def swap(before, after, label):
    global source
    count = source.count(before)
    if count != 1:
        raise RuntimeError(f"{label}: se esperaba 1 aparición, se encontraron {count}")
    source = source.replace(before, after, 1)


swap(
    '''        long pending = PaymentRules.pendingCents(payments);
        for (Models.Payment p : payments) if (p.paid) paidCount++;''',
    '''        List<Models.Payment> allPayments = store.allPayments();
        long pending = PaymentRules.pendingCents(allPayments);
        Map<YearMonth, Long> pendingByMonth = PaymentRules.pendingByMonth(allPayments);
        for (Models.Payment p : payments) if (p.paid) paidCount++;''',
    "Suma global y agrupación por mes",
)

swap(
    '''        hero.addView(label("TOTAL PENDIENTE", 12, Color.rgb(216, 221, 255), true));
        hero.addView(label(Models.money(pending), 29, WHITE, true), margins(-1, -2, 9, 10));''',
    '''        hero.addView(label("SALDO ACUMULADO TOTAL", 12, RED, true),
                margins(-1, -2, 0, 13));
        if (pendingByMonth.isEmpty()) {
            hero.addView(label("Sin saldos pendientes", 14, MUTED, false), margins(-1, -2, 0, 8));
        } else {
            for (Map.Entry<YearMonth, Long> entry : pendingByMonth.entrySet()) {
                LinearLayout monthRow = row();
                monthRow.addView(label(shortMonthLabel(entry.getKey()), 15, INK, false), weighted(1));
                monthRow.addView(label(Models.money(entry.getValue()), 15, RED, true));
                hero.addView(monthRow, margins(-1, -2, 0, 8));
            }
        }
        View divider = new View(this);
        divider.setBackgroundColor(Color.rgb(245, 194, 202));
        hero.addView(divider, margins(-1, dp(1), 7, 11));
        LinearLayout totalRow = row();
        totalRow.addView(label("TOTAL", 17, RED, true), weighted(1));
        totalRow.addView(label(Models.money(pending), 25, RED, true));
        hero.addView(totalRow, margins(-1, -2, 0, 11));''',
    "Burbuja mensual con suma general",
)

swap(
    '''        hero.setBackground(shape(INDIGO, 22));''',
    '''        GradientDrawable balanceBackground = shape(Color.rgb(255, 240, 242), 22);
        balanceBackground.setStroke(dp(1), Color.rgb(245, 194, 202));
        hero.setBackground(balanceBackground);''',
    "Burbuja con fondo rojo claro y borde sutil",
)

swap(
    '''                Color.rgb(235, 238, 255), false));''',
    '''                MUTED, false));''',
    "Conteo mensual en color legible sobre rojo claro",
)

swap(
    '''    private String dateLabel(LocalDate date) {''',
    '''    private String shortMonthLabel(YearMonth month) {
        String shortName = month.getMonth().getDisplayName(TextStyle.SHORT,
                new Locale("es", "MX")).replace(".", "");
        return Character.toUpperCase(shortName.charAt(0)) + shortName.substring(1) +
                ". " + month.getYear();
    }

    private String dateLabel(LocalDate date) {''',
    "Mes abreviado y año, incluso al cambiar de año",
)

swap(
    '''        hero.addView(label(payments.size() + " pagos programados   ·   " + paidCount + " pagados", 13,''',
    '''        hero.addView(label(monthLabel(visibleMonth) + ": " + payments.size() +
                " pagos programados   ·   " + paidCount + " pagados", 13,''',
    "Aclarar que el conteo corresponde al mes elegido",
)

before_imports = 'import java.math.RoundingMode;'
after_imports = '''import java.math.RoundingMode;
import java.time.YearMonth;
import java.util.Map;
import java.util.TreeMap;'''
if rules.count(before_imports) != 1:
    raise RuntimeError("No se pudo ubicar la lista de imports de PaymentRules")
rules = rules.replace(before_imports, after_imports, 1)

before_method = '''    static long parseCents(String raw) {'''
new_method = '''    /** Importe pendiente por mes de vencimiento, ordenado por mes y año. */
    static Map<YearMonth, Long> pendingByMonth(Iterable<Models.Payment> payments) {
        Map<YearMonth, Long> totals = new TreeMap<>();
        for (Models.Payment p : payments) {
            if (!isPending(p)) continue;
            YearMonth month = YearMonth.from(p.date());
            long next = Math.addExact(totals.getOrDefault(month, 0L), p.amountCents);
            totals.put(month, next);
        }
        return totals;
    }

    static long parseCents(String raw) {'''
if rules.count(before_method) != 1:
    raise RuntimeError("No se pudo ubicar el cálculo monetario de PaymentRules")
rules = rules.replace(before_method, new_method, 1)

path.write_text(source, encoding="utf-8")
rules_path.write_text(rules, encoding="utf-8")
print("Personal 3.0: burbuja con meses y total pendiente general.")
