import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.service.ExecutionService;
import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;

/** Read-only behavioural demos against the real ExecutionService with fake transports. */
public class Demo {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }

  static Map<String, Object> out(Map<String, Object> resp, String name) {
    return Trees.map(Trees.map(Trees.map(resp.get("execution")).get("outputs")).get("output:" + name));
  }
  static List<Object> reads(Map<String, Object> resp) {
    return new ArrayList<>(Trees.map(Trees.map(resp.get("execution")).get("reads")).values());
  }
  static Object metrics(Map<String, Object> resp) {
    return Trees.map(Trees.map(resp.get("execution")).get("metrics")).get("physical_attempts");
  }
  static String show(Map<String, Object> o) { return o.get("status") + " value=" + o.get("value") + " reasons=" + o.get("reasons"); }

  static Map<String, Object> http(String url) {
    return o("$read", "http@1", "binding", o("request", o("method", "GET", "url", url),
        "decode", o("mode", "json_fields", "fields", o("v", "/v"))), "returns", o("Record", o("v", "Bool")));
  }

  public static void main(String[] a) {
    // ---------- Demo A: $default over a branch whose condition is unknown ----------
    AtomicInteger calls = new AtomicInteger();
    ProviderAdapter.Transport t = (req, body, ctx) -> {
      calls.incrementAndGet();
      ctx.acquireAttempt();
      return CompletableFuture.completedFuture(o("status", 200, "body", o("v", true)));
    };
    ExecutionService svc = new ExecutionService(new ProviderRegistry(List.of(new HttpProviderAdapter(t))),
        (u, r) -> { throw new AssertionError(); });
    Map<String, Object> dsl = o("authoring", "v5-author/1", "dsl", "5", "id", "demo-a",
        "effects", o("r1", http("https://one.example.invalid/x"), "r2", http("https://two.example.invalid/y")),
        "features", o("u", o("$unknown", "undecided", "type", "Bool")),
        "outputs", o(
            "O1", o("type", "Bool", "value", o("$default",
                o("$if", "=features.u", "then", "=effects.r1.v", "else", "=effects.r2.v"), "if_unknown", false)),
            "O2", o("type", "Bool", "value", "=effects.r1.v and effects.r2.v")));
    Map<String, Object> onlyO1 = svc.debugExecute(o("dsl", dsl, "execution", o("allow_dispatch", true, "outputs", List.of("O1"))));
    System.out.println("A1 live, outputs=[O1]      : O1 " + show(out(onlyO1, "O1")) + " calls=" + calls.get());
    Map<String, Object> both = svc.debugExecute(o("dsl", dsl, "execution", o("allow_dispatch", true)));
    System.out.println("A2 live, outputs=[O1,O2]   : O1 " + show(out(both, "O1")) + " | O2 " + show(out(both, "O2")) + " calls=" + calls.get());
    Map<String, Object> frozen = svc.debugExecute(o("dsl", dsl, "execution", o("frozen_reads", reads(both), "outputs", List.of("O1"))));
    System.out.println("A3 frozen w/ A2 receipts, [O1]: O1 " + show(out(frozen, "O1")) + " calls=" + calls.get());
    Map<String, Object> frozenNone = svc.debugExecute(o("dsl", dsl, "execution", o("outputs", List.of("O1"))));
    System.out.println("A4 frozen w/o receipts,  [O1]: O1 " + show(out(frozenNone, "O1")) + " calls=" + calls.get());

    // ---------- Demo B: gate/confirm share a measurement id but not a raw ----------
    AtomicInteger jevCalls = new AtomicInteger();
    String[][] script = {{"0.10", "0.85", "0.05"}, {"0.90", "0.05", "0.05"}};
    ProviderAdapter.Transport jt = (req, body, ctx) -> {
      ctx.acquireAttempt();
      String[] p = script[Math.min(jevCalls.getAndIncrement(), 1)];
      return CompletableFuture.completedFuture(o("seam", o("probabilities",
          o("yes", new BigDecimal(p[0]), "no", new BigDecimal(p[1]), "unknown", new BigDecimal(p[2])))));
    };
    ExecutionService jsvc = new ExecutionService(new ProviderRegistry(List.of(new JevProviderAdapter(jt, h -> null))),
        (u, r) -> { throw new AssertionError(); });
    Map<String, Object> q = o("seam", o("type", "choice", "instructions", "seam open?",
        "criteria", o("yes", "open", "no", "closed", "unknown", "cannot tell")));
    java.util.function.Function<String, Map<String, Object>> jev = tau -> o("$read", "jev@1", "binding",
        o("request", o("model", "example-model@1", "questions", q, "state", o()),
          "decode", o("mode", "yes_no_at_least@1", "thresholds", o("tau_yes", new BigDecimal(tau), "tau_no", new BigDecimal("0.8")))),
        "returns", "Bool");
    Map<String, Object> gateOnly = o("authoring", "v5-author/1", "dsl", "5", "id", "demo-b",
        "effects", o("gate", jev.apply("0.3")),
        "outputs", o("gate", o("type", "Bool", "value", "=effects.gate")));
    Map<String, Object> r1 = jsvc.debugExecute(o("dsl", gateOnly, "execution", o("allow_dispatch", true)));
    System.out.println("B1 live gate-only          : gate " + show(out(r1, "gate")) + " jevCalls=" + jevCalls.get());
    Map<String, Object> both2 = o("authoring", "v5-author/1", "dsl", "5", "id", "demo-b",
        "effects", o("gate", jev.apply("0.3"), "confirm", jev.apply("0.7")),
        "outputs", o("gate", o("type", "Bool", "value", "=effects.gate"),
            "confirm", o("type", "Bool", "value", "=effects.confirm"),
            "incoherent", o("type", "Bool", "value", "=effects.confirm and not effects.gate")));
    Map<String, Object> r2 = jsvc.debugExecute(o("dsl", both2, "execution", o("allow_dispatch", true, "frozen_reads", reads(r1))));
    System.out.println("B2 live gate+confirm w/ B1 receipts: gate " + show(out(r2, "gate")) + " | confirm " + show(out(r2, "confirm"))
        + " | confirm and not gate " + show(out(r2, "incoherent")) + " jevCalls=" + jevCalls.get());
    for (Object rr : reads(r2)) {
      Map<String, Object> m = Trees.map(rr);
      System.out.println("   read measurement_id=" + Trees.map(m.get("request")).get("measurement_id").toString().substring(0, 12)
          + " acquisition=" + m.get("acquisition"));
    }
    Map<String, Object> r3 = jsvc.debugExecute(o("dsl", both2, "execution", o("frozen_reads", reads(r2))));
    System.out.println("B3 frozen strict replay    : confirm and not gate " + show(out(r3, "incoherent")) + " jevCalls=" + jevCalls.get());
    // a third decoder of the same measurement, derived from frozen raw: conflicting raws
    Map<String, Object> three = o("authoring", "v5-author/1", "dsl", "5", "id", "demo-b",
        "effects", o("gate", jev.apply("0.3"), "confirm", jev.apply("0.7"), "mid", jev.apply("0.5")),
        "outputs", o("mid", o("type", "Bool", "value", "=effects.mid")));
    try {
      Map<String, Object> r4 = jsvc.debugExecute(o("dsl", three, "execution", o("frozen_reads", reads(r2), "allow_derived_decode", true)));
      System.out.println("B4 derived third decoder   : " + show(out(r4, "mid")) + " top=" + r4.keySet());
    } catch (RuntimeException e) {
      System.out.println("B4 derived third decoder   : threw " + e);
    }
  }
}
