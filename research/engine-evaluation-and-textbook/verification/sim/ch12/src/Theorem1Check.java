import static dsl.runtime.codec.Trees.object;

import dsl.engine.Value;
import dsl.runtime.Engine;
import dsl.runtime.ir.Program;
import dsl.runtime.read.ProviderBinding;
import dsl.runtime.read.Receipt;
import dsl.runtime.registry.Environment;
import dsl.runtime.run.RunClock;
import dsl.runtime.run.RunOptions;
import dsl.runtime.run.RunResult;
import java.util.*;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.stream.Collectors;

/**
 * Engine runs behind four claims of chapter 12 (read-only harness). Programs use the author-DSL
 * maps of engine/runtime/src/test/java/dsl/runtime/RuntimeSemanticsTest.java (lines 29-91).
 * Frozen replay = allowDispatch(false) with a receipt library; live = allowDispatch(true) with a
 * fake provider that answers every question with the same recorded value.
 *
 * 1. A read absorbed by `and` and inspected by a `$if` whose condition is unknown: a sibling
 *    receipt makes the frozen replay more certain than the live run.
 * 2. The wave budget stops the live run; the frozen replay is not subject to it.
 * 3. A guard on the first row of a decision list, all values known.
 * 4. An `or` term set to false opens a lazy read that was never dispatched.
 */
public class Theorem1Check {
  /** Reads dispatched in one wave reach the provider in no fixed order; print them sorted. */
  static List<String> sorted(List<String> calls) {
    List<String> s = new ArrayList<>(calls);
    Collections.sort(s);
    return s;
  }
  static Object ref(String name) { return object("ref", name); }

  static Object op(String name, Object... values) { return object(name, Arrays.asList(values)); }

  static Object unknown(String type) {
    return object("unknown", object("type", type, "reason", "missing evidence"));
  }

  static Object read(String question) {
    return object("read", object("using", "fake", "question", question, "returns", "Bool",
        "required", Map.of(), "context", Map.of()));
  }

  static Object iff(Object c, Object y, Object n) {
    return object("if", object("when", c, "then", y, "else", n));
  }

  static Map<String, Object> output(Object value) { return object("type", "Bool", "value", value); }

  static Map<String, Object> document(Map<String, Object> effects, Map<String, Object> outputs,
      Map<String, Object> inputs) {
    Map<String, Object> d = object("dsl", "5", "id", "contract", "effects", effects, "outputs", outputs);
    if (inputs != null) d.put("inputs", inputs);
    return d;
  }

  static RunResult run(Map<String, Object> source, ProviderBinding.Provider provider,
      Map<String, Object> inputs, RunOptions options) {
    Engine e = new Engine();
    Program p = e.load(source,
        Environment.standard().provider(ProviderBinding.fixed("fake", provider)).freeze());
    return e.evaluatePlain(p, inputs, options);
  }

  static RunOptions options(RunOptions.Limits limits, boolean dispatch, List<Receipt> receipts) {
    return RunOptions.builder().limits(limits).allowDispatch(dispatch).sample("default")
        .receipts(receipts).clock(RunClock.SYSTEM).stop(new AtomicBoolean()).build();
  }

  static ProviderBinding.Provider answers(Map<String, Boolean> recorded, List<String> calls) {
    return (r, c) -> {
      calls.add(r.question);
      return CompletableFuture.completedFuture(
          ProviderBinding.Answer.value(Value.bool(recorded.get(r.question))));
    };
  }

  static ProviderBinding.Provider never() {
    return (r, c) -> { throw new AssertionError("unexpected dispatch " + r.question); };
  }

  static List<Receipt> receipts(RunResult r) {
    return r.evidence().stream().map(pair -> pair.receipt).collect(Collectors.toList());
  }

  static String show(RunResult r, String name) {
    RunResult.Output o = r.outputs.get("output:" + name);
    return o.status + " value=" + o.value + " reasons=" + o.reasons;
  }

  public static void main(String[] args) {
    // ---- 1. Absorbed and inspected: a sibling receipt reaches the frozen replay ----------------
    // E = ($if unknown then k else false) or (k and inputs.z), with inputs.z = false. Live, k is
    // absorbed by z on the right and only inspected for branch agreement on the left: never sent.
    Map<String, Object> effects = object("k", object("expr", read("k")));
    Object e = op("or", iff(unknown("Bool"), ref("effects.k"), false),
        op("and", ref("effects.k"), ref("inputs.z")));
    Map<String, Object> inputsDecl = object("z", object("type", "Bool"));
    Map<String, Object> inputs = Map.of("z", false);
    Map<String, Boolean> recorded = Map.of("k", false);

    // A sibling candidate that needs k: its live run puts k into the receipt library.
    List<String> siblingCalls = new CopyOnWriteArrayList<>();
    RunResult sibling = run(document(effects, object("s", output(ref("effects.k"))), inputsDecl),
        answers(recorded, siblingCalls), inputs, options(RunOptions.Limits.defaults(), true, List.of()));
    List<Receipt> library = receipts(sibling);
    System.out.println("== 1. absorbed by and, inspected by $if; sibling receipt for k");
    System.out.println("sibling live: calls=" + sorted(siblingCalls) + " receipts=" + library.size()
        + " s: " + show(sibling, "s"));

    List<String> liveCalls = new CopyOnWriteArrayList<>();
    RunResult live = run(document(effects, object("e", output(e)), inputsDecl),
        answers(recorded, liveCalls), inputs, options(RunOptions.Limits.defaults(), true, List.of()));
    System.out.println("h' live alone: calls=" + sorted(liveCalls) + " e: " + show(live, "e")
        + " receipts=" + receipts(live).size() + " termination=" + live.termination);

    RunResult frozen = run(document(effects, object("e", output(e)), inputsDecl), never(), inputs,
        options(RunOptions.Limits.defaults(), false, library));
    System.out.println("h' frozen on library: e: " + show(frozen, "e") + " termination=" + frozen.termination);

    // ---- 2. Execution limit: the live run stops on the wave budget ------------------------------
    // o = $if g1 then ($if g2 then r3 else false) else false; three chained lazy reads.
    Map<String, Object> effects2 = object("g1", object("expr", read("g1")),
        "g2", object("expr", read("g2")), "r3", object("expr", read("r3")));
    Object o = iff(ref("effects.g1"), iff(ref("effects.g2"), ref("effects.r3"), false), false);
    Map<String, Object> doc2 = document(effects2, object("o", output(o)), null);
    Map<String, Boolean> recorded2 = Map.of("g1", true, "g2", true, "r3", true);
    RunOptions.Limits two = RunOptions.Limits.builder().rounds(2).build();

    List<String> recCalls = new CopyOnWriteArrayList<>();
    RunResult recording = run(doc2, answers(recorded2, recCalls), Map.of(),
        options(RunOptions.Limits.defaults(), true, List.of()));
    System.out.println("== 2. wave budget (maxRounds = 2)");
    System.out.println("recording, default limits: calls=" + sorted(recCalls) + " o: " + show(recording, "o"));

    List<String> calls2 = new CopyOnWriteArrayList<>();
    RunResult live2 = run(doc2, answers(recorded2, calls2), Map.of(), options(two, true, List.of()));
    System.out.println("h' live, maxRounds=2: calls=" + sorted(calls2) + " o: " + show(live2, "o")
        + " termination=" + live2.termination);

    RunResult frozen2 = run(doc2, never(), Map.of(), options(two, false, receipts(recording)));
    System.out.println("h' frozen, maxRounds=2: o: " + show(frozen2, "o") + " termination=" + frozen2.termination);

    // ---- 3. A guard on a decision-list row, all values known ------------------------------------
    // rows [c1 -> false, c2 -> true] otherwise false; the guard turns c1 into (c1 and G).
    Map<String, Object> inputs3Decl = object("c1", object("type", "Bool"),
        "c2", object("type", "Bool"), "g", object("type", "Bool"));
    Map<String, Object> inputs3 = Map.of("c1", true, "c2", true, "g", false);
    Object before3 = object("rows", object("cases", List.of(
        object("when", ref("inputs.c1"), "then", false),
        object("when", ref("inputs.c2"), "then", true)), "otherwise", false));
    Object after3 = object("rows", object("cases", List.of(
        object("when", op("and", ref("inputs.c1"), ref("inputs.g")), "then", false),
        object("when", ref("inputs.c2"), "then", true)), "otherwise", false));
    Map<String, Object> doc3 = document(object(), object("before", output(before3),
        "after", output(after3)), inputs3Decl);
    RunResult r3 = run(doc3, never(), inputs3, options(RunOptions.Limits.defaults(), false, List.of()));
    System.out.println("== 3. decision list, c1=T c2=T G=F (all known)");
    System.out.println("before: " + show(r3, "before") + " | after: " + show(r3, "after"));

    // ---- 4. An `or` term set to false opens a lazy read never dispatched -----------------------
    // h: bv or ($if g2 then r2 else false); ablation replaces the term bv with false.
    Map<String, Object> effects4 = object("bv", object("expr", read("bv")),
        "g2", object("expr", read("g2")), "r2", object("expr", read("r2")));
    Object lazy = iff(ref("effects.g2"), ref("effects.r2"), false);
    Map<String, Boolean> recorded4 = Map.of("bv", true, "g2", true, "r2", true);
    List<String> calls4 = new CopyOnWriteArrayList<>();
    RunResult h4 = run(document(effects4, object("e", output(op("or", ref("effects.bv"), lazy))), null),
        answers(recorded4, calls4), Map.of(), options(RunOptions.Limits.defaults(), true, List.of()));
    System.out.println("== 4. or-term ablation");
    System.out.println("h live: calls=" + sorted(calls4) + " e: " + show(h4, "e"));
    RunResult ablated = run(document(effects4, object("e", output(op("or", false, lazy))), null),
        never(), Map.of(), options(RunOptions.Limits.defaults(), false, receipts(h4)));
    System.out.println("ablated frozen on h's receipts: e: " + show(ablated, "e"));
  }
}
