import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.service.ExecutionService;
import java.math.BigDecimal;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** Is a receipt whose typed value disagrees with its own raw accepted in strict frozen replay? */
public class TamperDemo {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  @SuppressWarnings("unchecked")
  static Object deepCopy(Object x) {
    if (x instanceof Map) { Map<String, Object> m = new LinkedHashMap<>(); ((Map<String, Object>) x).forEach((k, v) -> m.put(k, deepCopy(v))); return m; }
    if (x instanceof List) { List<Object> l = new ArrayList<>(); for (Object v : (List<Object>) x) l.add(deepCopy(v)); return l; }
    return x;
  }
  public static void main(String[] a) {
    ProviderAdapter.Transport jt = (req, body, ctx) -> { ctx.acquireAttempt();
      return CompletableFuture.completedFuture(o("seam", o("probabilities",
          o("yes", new BigDecimal("0.10"), "no", new BigDecimal("0.85"), "unknown", new BigDecimal("0.05"))))); };
    ExecutionService svc = new ExecutionService(new ProviderRegistry(List.of(new JevProviderAdapter(jt, h -> null))), (u, r) -> { throw new AssertionError(); });
    Map<String, Object> q = o("seam", o("type", "choice", "instructions", "seam open?", "criteria", o("yes", "open", "no", "closed", "unknown", "cannot tell")));
    Map<String, Object> dsl = o("authoring", "v5-author/1", "dsl", "5", "id", "tamper",
        "effects", o("gate", o("$read", "jev@1", "binding", o("request", o("model", "example-model@1", "questions", q, "state", o()),
            "decode", o("mode", "yes_no_at_least@1", "thresholds", o("tau_yes", new BigDecimal("0.3"), "tau_no", new BigDecimal("0.8")))), "returns", "Bool")),
        "outputs", o("gate", o("type", "Bool", "value", "=effects.gate")));
    Map<String, Object> live = svc.debugExecute(o("dsl", dsl, "execution", o("allow_dispatch", true)));
    System.out.println("live: " + Demo.show(Demo.out(live, "gate")));
    List<Object> reads = (List<Object>) deepCopy(Demo.reads(live));
    Map<String, Object> rec = (Map<String, Object>) ((Map<String, Object>) reads.get(0)).get("dispatched_receipt");
    System.out.println("receipt value field: " + rec.get("value"));
    ((Map<String, Object>) rec.get("value")).put("value", true);   // flip typed value, keep raw
    for (boolean derive : new boolean[] {false, true}) {
      try {
        Map<String, Object> r = svc.debugExecute(o("dsl", dsl, "execution", o("frozen_reads", reads, "allow_derived_decode", derive)));
        System.out.println("tampered replay derive=" + derive + ": " + Demo.show(Demo.out(r, "gate")));
      } catch (RuntimeException e) { System.out.println("tampered replay derive=" + derive + ": rejected " + e.getMessage()); }
    }
  }
}
