import static dsl.runtime.codec.Trees.object;

import dsl.engine.Type;
import dsl.engine.Value;
import dsl.runtime.Engine;
import dsl.runtime.ir.Program;
import dsl.runtime.read.ProviderBinding;
import dsl.runtime.read.Receipt;
import dsl.runtime.registry.Environment;
import dsl.runtime.run.RunClock;
import dsl.runtime.run.RunOptions;
import dsl.runtime.run.RunResult;
import dsl.runtime.run.RunTarget;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.stream.Collectors;

/**
 * Whether a blocked read argument counts as "input-only" depends on the evaluation path, so the
 * same program can end in different states under different receipt availability (read-only
 * harness). Interpreter.read lets an input-only blocker decide at once; an argument whose
 * dependencies include a read joins the worst-state merge with the other arguments.
 *
 * Every program here reads r with required arguments a = (k and z) or u and b = r2, where input
 * z = false and input u is not provided (absent). If k has no answer, `and` stops at z and a is
 * absent with input-only dependencies; if k answers false, `and` stops at k and the same absent
 * value depends on a read.
 *
 * Built against the engine as checked in, it prints replay_provenance.out. Built against the engine
 * with no_input_only_shortcut.patch applied (the shortcut removed, so every blocked read waits for
 * all of its required arguments), it prints replay_provenance_no_shortcut.out.
 */
public class ReplayProvenanceCheck {
  /** Reads dispatched in one wave reach the provider in no fixed order; print them sorted. */
  static List<String> sorted(List<String> calls) {
    List<String> s = new ArrayList<>(calls);
    Collections.sort(s);
    return s;
  }
  static Object ref(String name) { return object("ref", name); }
  static Object op(String name, Object... values) { return object(name, Arrays.asList(values)); }
  static Object read(String q, Map<String, Object> required) {
    return object("read", object("using", "fake", "question", q, "returns", "Bool",
        "required", required, "context", Map.of()));
  }
  static Object iff(Object c, Object y, Object n) {
    return object("if", object("when", c, "then", y, "else", n));
  }
  static Object ifAbsentTrue(Object v) {
    return object("default", object("value", v, "on", List.of("absent"), "use", true));
  }
  static Map<String, Object> output(Object value) { return object("type", "Bool", "value", value); }

  static Map<String, Object> effects() {
    Object a = op("or", op("and", ref("effects.k"), ref("inputs.z")), ref("inputs.u"));
    return object("k", object("expr", read("k", Map.of())),
        "g", object("expr", read("g", Map.of())),
        "r2", object("expr", read("r2", Map.of())),
        "r", object("expr", read("r", object("a", a, "b", ref("effects.r2")))));
  }
  static Map<String, Object> doc(Map<String, Object> outputs) {
    Map<String, Object> d = object("dsl", "5", "id", "contract", "effects", effects(), "outputs", outputs);
    d.put("inputs", object("z", object("type", "Bool"), "u", object("type", "Bool")));
    return d;
  }

  static RunResult run(Map<String, Object> source, ProviderBinding.Provider p, RunOptions o) {
    Engine e = new Engine();
    Program prog = e.load(source, Environment.standard().provider(ProviderBinding.fixed("fake", p)).freeze());
    return e.evaluatePlain(prog, Map.of("z", false), o);
  }
  static RunOptions opts(boolean dispatch, List<Receipt> receipts, Set<RunTarget> targets) {
    RunOptions.Builder b = RunOptions.builder().limits(RunOptions.Limits.defaults()).allowDispatch(dispatch)
        .sample("default").receipts(receipts).clock(RunClock.SYSTEM).stop(new AtomicBoolean());
    if (targets != null) b.targets(targets);
    return b.build();
  }
  static ProviderBinding.Provider live(List<String> calls, Value.State r2) {
    return (req, c) -> {
      calls.add(req.question);
      Value v;
      switch (req.question) {
        case "k": v = Value.bool(false); break;
        case "g": v = Value.bool(true); break;
        case "r2": v = Value.state(Type.BOOL, r2, "r2"); break;
        default: throw new AssertionError("unexpected " + req.question);
      }
      return CompletableFuture.completedFuture(ProviderBinding.Answer.value(v));
    };
  }
  static ProviderBinding.Provider never() {
    return (r, c) -> { throw new AssertionError("unexpected dispatch " + r.question); };
  }
  static List<Receipt> receipts(RunResult r) {
    return r.evidence().stream().map(p -> p.receipt).collect(Collectors.toList());
  }
  static Set<RunTarget> only(String... names) {
    Set<RunTarget> s = new LinkedHashSet<>();
    for (String n : names) s.add(RunTarget.output(n));
    return s;
  }
  static String show(RunResult r, String... names) {
    List<String> parts = new ArrayList<>();
    for (String n : names) {
      RunResult.Output o = r.outputs.get("output:" + n);
      parts.add(n + "=" + o.status + " " + o.value);
    }
    return String.join(" | ", parts);
  }

  /** Oracle replay by restarts: each frozen run gets the library receipts of the reads blocking so far. */
  static RunResult oracle(Map<String, Object> source, List<Receipt> library, Set<RunTarget> targets) {
    Map<String, Receipt> byKey = new LinkedHashMap<>();
    library.forEach(r -> byKey.put(r.key, r));
    Set<String> have = new LinkedHashSet<>();
    while (true) {
      List<Receipt> given = have.stream().map(byKey::get).collect(Collectors.toList());
      RunResult r = run(source, never(), opts(false, given, targets));
      Set<String> add = new LinkedHashSet<>();
      r.blockingReads.values().forEach(keys -> keys.stream()
          .filter(k -> byKey.containsKey(k) && !have.contains(k)).forEach(add::add));
      if (add.isEmpty()) return r;
      have.addAll(add);
    }
  }

  public static void main(String[] args) {
    System.out.println("== A. sibling receipt for an absorbed read; no $if anywhere");
    Map<String, Object> hp = doc(object("e", output(ifAbsentTrue(ref("effects.r")))));
    Map<String, Object> sib = doc(object("s1", output(ref("effects.k")), "s2", output(ref("effects.r2"))));
    List<String> c = new CopyOnWriteArrayList<>();
    RunResult sibling = run(sib, live(c, Value.State.UNKNOWN), opts(true, List.of(), null));
    System.out.println("sibling live: calls=" + sorted(c) + " " + show(sibling, "s1", "s2"));
    c = new CopyOnWriteArrayList<>();
    RunResult l = run(hp, live(c, Value.State.UNKNOWN), opts(true, List.of(), null));
    System.out.println("h' live alone: calls=" + sorted(c) + " " + show(l, "e") + " reasons=" + l.termination.get("reasons"));
    RunResult f = run(hp, never(), opts(false, receipts(sibling), null));
    System.out.println("h' frozen on sibling receipts: " + show(f, "e") + " reasons=" + f.termination.get("reasons"));

    // o2 asks k only after g answers, so e is settled before k arrives in the live run.
    Map<String, Object> outB = object("e", output(ifAbsentTrue(ref("effects.r"))),
        "o2", output(iff(ref("effects.g"), ref("effects.k"), false)), "o3", output(ref("effects.r2")));
    System.out.println("== B. one program replayed on its own receipts");
    c = new CopyOnWriteArrayList<>();
    RunResult lb = run(doc(outB), live(c, Value.State.UNKNOWN), opts(true, List.of(), null));
    System.out.println("live: calls=" + sorted(c) + " " + show(lb, "e", "o2", "o3") + " rounds=" + lb.termination.get("rounds"));
    RunResult fb = run(doc(outB), never(), opts(false, receipts(lb), null));
    System.out.println("strict replay on its own receipts: " + show(fb, "e", "o2", "o3"));

    System.out.println("== C. as B without $default; r2 answers error");
    Map<String, Object> outC = object("e", output(ref("effects.r")),
        "o2", output(iff(ref("effects.g"), ref("effects.k"), false)), "o3", output(ref("effects.r2")));
    c = new CopyOnWriteArrayList<>();
    RunResult lc = run(doc(outC), live(c, Value.State.ERROR), opts(true, List.of(), null));
    System.out.println("live: calls=" + sorted(c) + " " + show(lc, "e", "o2", "o3"));
    RunResult fc = run(doc(outC), never(), opts(false, receipts(lc), null));
    System.out.println("strict replay on its own receipts: " + show(fc, "e", "o2", "o3"));

    System.out.println("== D. live value of e, with all outputs requested and with only e");
    Map<String, Object> outD = object("e", output(ifAbsentTrue(ref("effects.r"))),
        "o2", output(ref("effects.k")), "o3", output(ref("effects.r2")));
    c = new CopyOnWriteArrayList<>();
    RunResult ld = run(doc(outD), live(c, Value.State.UNKNOWN), opts(true, List.of(), null));
    System.out.println("live, all outputs: calls=" + sorted(c) + " " + show(ld, "e", "o2", "o3"));
    c = new CopyOnWriteArrayList<>();
    RunResult le = run(doc(outD), live(c, Value.State.UNKNOWN), opts(true, List.of(), only("e")));
    System.out.println("live, only e: calls=" + sorted(c) + " " + show(le, "e"));

    System.out.println("== E. oracle replay of B (restarts, adding only blocking reads)");
    RunResult ob = oracle(doc(outB), receipts(lb), null);
    System.out.println("all outputs: " + show(ob, "e", "o2", "o3"));
    RunResult oe = oracle(doc(outB), receipts(lb), only("e"));
    System.out.println("only e: " + show(oe, "e"));
    c = new CopyOnWriteArrayList<>();
    RunResult lbe = run(doc(outB), live(c, Value.State.UNKNOWN), opts(true, List.of(), only("e")));
    System.out.println("live, only e: calls=" + sorted(c) + " " + show(lbe, "e"));
  }
}
