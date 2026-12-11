import dsl.language.*;
import dsl.engine.Value;
import dsl.runtime.codec.Trees;
import dsl.runtime.registry.Environment;
import dsl.runtime.run.*;
import java.util.*;

/** Extracts operator truth tables from the real interpreter (read-only harness). */
public class Tables {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  static final String[] S = {"T", "F", "U", "A", "E"};
  static final Map<String, String> REF = Map.of(
      "T", "inputs.t", "F", "inputs.f", "U", "features.u", "A", "inputs.a", "E", "features.e");
  static final Map<String, String> REF2 = Map.of(
      "T", "inputs.t2", "F", "inputs.f2", "U", "features.u2", "A", "inputs.a2", "E", "features.e2");

  public static void main(String[] args) {
    Map<String, Object> outputs = new LinkedHashMap<>();
    for (String x : S) {
      outputs.put("not_" + x, o("type", "Bool", "value", "=not " + REF.get(x)));
      outputs.put("id_" + x, o("type", "Bool", "value", "=" + REF.get(x)));
      for (String y : S) {
        String a = REF.get(x), b = REF2.get(y);
        outputs.put("and_" + x + y, o("type", "Bool", "value", "=" + a + " and " + b));
        outputs.put("or_" + x + y, o("type", "Bool", "value", "=" + a + " or " + b));
        outputs.put("eq_" + x + y, o("type", "Bool", "value", "=" + a + " == " + b));
        // $if with a cond x and two branches y (then) and constant 'K' (else)
        outputs.put("ifdiff_" + x + y, o("type", "Bool", "value",
            o("$if", "=" + a, "then", "=" + b, "else", "=" + REF.get("T"))));
        outputs.put("ifsame_" + x + y, o("type", "Bool", "value",
            o("$if", "=" + a, "then", "=" + b, "else", "=" + b)));
        // $first two rows: when x then 'P1'; when y then 'P2'; otherwise 'O'
        outputs.put("first_" + x + y, o("type", "Text", "value",
            o("$first", List.of(o("when", "=" + a, "then", "P1"), o("when", "=" + b, "then", "P2")),
              "otherwise", "O")));
        outputs.put("firstagree_" + x + y, o("type", "Text", "value",
            o("$first", List.of(o("when", "=" + a, "then", "P"), o("when", "=" + b, "then", "P")),
              "otherwise", "P")));
      }
      outputs.put("defU_" + x, o("type", "Bool", "value",
          o("$default", "=" + REF.get(x), "if_unknown", true)));
      outputs.put("defA_" + x, o("type", "Bool", "value",
          o("$default", "=" + REF.get(x), "if_absent", true)));
      outputs.put("defUA_" + x, o("type", "Bool", "value",
          o("$default", "=" + REF.get(x), "if_absent", true, "if_unknown", false)));
    }
    // non-monotone default composed with and: $default(U and A, if_unknown: true)
    for (String x : S) for (String y : S)
      outputs.put("defUand_" + x + y, o("type", "Bool", "value",
          o("$default", "=" + REF.get(x) + " and " + REF2.get(y), "if_unknown", true)));
    Map<String, Object> doc = o(
        "authoring", Authoring.VERSION, "dsl", "5", "id", "a1-tables",
        "inputs", o("t", "Bool", "f", "Bool", "a", "Bool", "t2", "Bool", "f2", "Bool", "a2", "Bool"),
        "features", o(
            "u", o("$unknown", "u1", "type", "Bool"),
            "u2", o("$unknown", "u2", "type", "Bool"),
            "e", "=1 / 0 > 1",
            "e2", "=2 / 0 > 1"),
        "outputs", outputs);
    RunResult r = new DslFacade().evaluatePlain(
        new DslFacade().load(doc, Environment.standard().freeze()),
        o("t", true, "f", false, "t2", true, "f2", false), RunOptions.defaults());
    r.outputs.forEach((k, v) -> {
      String shown;
      if (v.status == RunResult.Status.RESOLVED) shown = "known:" + v.value.payload();
      else if (v.value != null) shown = v.value.state().wireName + ":" + v.reasons;
      else shown = v.status + ":" + v.reasons;
      System.out.println(k.replace("output:", "") + "\t" + v.status + "\t" + shown);
    });
  }
}
