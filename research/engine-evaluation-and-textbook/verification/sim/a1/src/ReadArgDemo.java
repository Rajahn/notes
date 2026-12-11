import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.service.ExecutionService;
import java.util.*;
import java.util.concurrent.CompletableFuture;

/** semantics.md:84 says a blocked read merges the heaviest state of its non-known arguments. */
public class ReadArgDemo {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  public static void main(String[] a) {
    List<String> urls = new ArrayList<>();
    ProviderAdapter.Transport t = (req, body, ctx) -> {
      urls.add(String.valueOf(body.get("url"))); ctx.acquireAttempt();
      return CompletableFuture.completedFuture(o("status", 404, "body", o("v", true)));   // terminal http_status error
    };
    ExecutionService svc = new ExecutionService(new ProviderRegistry(List.of(new HttpProviderAdapter(t))), (u, r) -> { throw new AssertionError(); });
    Map<String, Object> r2 = o("$read", "http@1", "binding", o("request", o("method", "GET", "url", "https://two.example.invalid/y",
        "query", o("a", o("$expr", "=inputs.a"), "b", o("$expr", "=effects.r1.v"))),
        "decode", o("mode", "json_fields", "fields", o("v", "/v"))), "returns", o("Record", o("v", "Bool")));
    Map<String, Object> dsl = o("authoring", "v5-author/1", "dsl", "5", "id", "read-arg",
        "inputs", o("a", "Text"),
        "effects", o("r1", Demo.http("https://one.example.invalid/x"), "r2", r2),
        "outputs", o("r1v", o("type", "Bool", "value", "=effects.r1.v"), "r2v", o("type", "Bool", "value", "=effects.r2.v")));
    Map<String, Object> r = svc.debugExecute(o("dsl", dsl, "execution", o("allow_dispatch", true)));
    System.out.println("r1v " + Demo.show(Demo.out(r, "r1v")));
    System.out.println("r2v (args: inputs.a absent, effects.r1.v error) " + Demo.show(Demo.out(r, "r2v")) + " dispatched=" + urls);
  }
}
