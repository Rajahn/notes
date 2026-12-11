import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.service.ExecutionService;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicInteger;

/** Does an unknown selector make $switch / $if / $first dispatch their branch reads? */
public class SwitchDemo {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  public static void main(String[] a) {
    List<String> urls = new ArrayList<>();
    ProviderAdapter.Transport t = (req, body, ctx) -> {
      urls.add(String.valueOf(body.get("url")));
      ctx.acquireAttempt();
      return CompletableFuture.completedFuture(o("status", 200, "body", o("v", true)));
    };
    ExecutionService svc = new ExecutionService(new ProviderRegistry(List.of(new HttpProviderAdapter(t))),
        (u, r) -> { throw new AssertionError(); });
    Map<String, Object> effects = o("r1", Demo.http("https://one.example.invalid/x"), "r2", Demo.http("https://two.example.invalid/y"),
        "r3", Demo.http("https://three.example.invalid/z"));
    Map<String, Object> types = o("Kind", o("Enum", List.of("A", "B", "C")));
    Map<String, Map<String, Object>> outs = new LinkedHashMap<>();
    outs.put("switch", o("type", "Bool", "value", o("$switch", "=features.k", "cases",
        o("A", "=effects.r1.v", "B", "=effects.r2.v"), "otherwise", "=effects.r3.v")));
    outs.put("if", o("type", "Bool", "value", o("$if", "=features.u", "then", "=effects.r1.v", "else", "=effects.r2.v")));
    outs.put("first", o("type", "Bool", "value", o("$first", List.of(o("when", "=features.u", "then", "=effects.r1.v")), "otherwise", "=effects.r2.v")));
    for (Map.Entry<String, Map<String, Object>> e : outs.entrySet()) {
      urls.clear();
      Map<String, Object> dsl = o("authoring", "v5-author/1", "dsl", "5", "id", "switch-demo", "types", types,
          "effects", effects,
          "features", o("k", o("$unknown", "undecided kind", "type", "Kind"), "u", o("$unknown", "undecided", "type", "Bool")),
          "outputs", o("out", e.getValue()));
      Map<String, Object> r = svc.debugExecute(o("dsl", dsl, "execution", o("allow_dispatch", true)));
      System.out.println(e.getKey() + " with unknown selector/guard: out " + Demo.show(Demo.out(r, "out")) + "  dispatched=" + urls.size() + " " + urls);
    }
  }
}
