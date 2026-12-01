package mx.crediagenda.app;

import java.time.YearMonth;
import java.util.Arrays;
import java.util.List;
import java.util.Map;

final class VerifyGlobalBalance30 {
    private static void check(boolean ok, String message) {
        if (!ok) throw new AssertionError(message);
    }

    public static void main(String[] args) {
        Models.Payment december = new Models.Payment(1, 1, 3000000L, "2026-12-17", false, 0, 0);
        Models.Payment january = new Models.Payment(2, 2, 20000L, "2027-01-18", false, 0, 0);
        List<Models.Payment> payments = Arrays.asList(december, january);

        Map<YearMonth, Long> months = PaymentRules.pendingByMonth(payments);
        check(months.size() == 2, "Dos meses con deuda pendiente");
        check(months.get(YearMonth.of(2026, 12)) == 3000000L, "Diciembre 2026: $30,000");
        check(months.get(YearMonth.of(2027, 1)) == 20000L, "Enero 2027: $200");
        check(months.keySet().iterator().next().equals(YearMonth.of(2026, 12)),
            "La burbuja ordena diciembre 2026 antes de enero 2027");
        check(PaymentRules.pendingCents(payments) == 3020000L, "Total acumulado: $30,200");

        december.paid = true;
        months = PaymentRules.pendingByMonth(payments);
        check(!months.containsKey(YearMonth.of(2026, 12)), "El mes liquidado desaparece");
        check(months.get(YearMonth.of(2027, 1)) == 20000L, "La deuda de enero se mantiene");
        check(PaymentRules.pendingCents(payments) == 20000L, "Nuevo total: $200");

        december.paid = false;
        check(PaymentRules.pendingCents(payments) == 3020000L,
            "Deshacer pago restaura el importe original");
        System.out.println("Burbuja 3.0: dic. $30,000 + ene. $200 = $30,200; reversión OK");
    }
}
