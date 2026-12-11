import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.runtime.ir.ReachableDescription;
import dsl.runtime.source.SourceDocument;
import java.math.BigDecimal;
import java.nio.file.*;
import java.util.*;

/** Writes reachable-description/1 canonical strings of program variants (read-only harness). */
public class KDemo {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  static Map<String, Object> q(String text) {
    return o("type", "choice", "instructions", text,
        "criteria", o("yes", "clearly visible", "no", "clearly absent", "unknown", "cannot tell"));
  }
  static final String Q1 = "Is the seam along the sleeve visibly split open, exposing the inner lining?";
  static final String Q2 = "Is there a visible hole or tear in the knitted fabric of the front panel?";
  static Map<String, Object> read(Map<String, Object> questions, Object returns, String tau) {
    return o("$read", "jev@1", "binding", o("request", o("model", "example-model@1", "questions", questions,
        "state", o("images", o("$expr", "=inputs.images"), "note", o("$expr", "=inputs.note"))),
        "decode", o("mode", "yes_no_at_least@1", "thresholds", o("tau_yes", new BigDecimal(tau), "tau_no", new BigDecimal("0.8")))),
        "returns", returns);
  }
  static Map<String, Object> doc(Map<String, Object> effects, Map<String, Object> features, String value) {
    return o("authoring", "v5-author/1", "dsl", "5", "id", "k-demo",
        "inputs", o("images", o("List", o("Host", "media.image@1")), "note", "Text"),
        "effects", effects, "features", features,
        "outputs", o("damaged", o("type", "Bool", "value", value)));
  }
  public static void main(String[] a) throws Exception {
    ProviderHost host = new ProviderHost(new ProviderRegistry(List.of(new JevProviderAdapter((r, b, c) -> null, h -> null))));
    Map<String, Map<String, Object>> v = new LinkedHashMap<>();
    v.put("V1_one_read_two_questions", doc(o("panel", read(o("seam", q(Q1), "hole", q(Q2)), o("Record", o("seam", "Bool", "hole", "Bool")), "0.8")),
        o(), "=effects.panel.seam and effects.panel.hole"));
    v.put("V2_two_reads", doc(o("seam", read(o("seam", q(Q1)), "Bool", "0.8"), "hole", read(o("hole", q(Q2)), "Bool", "0.8")),
        o(), "=effects.seam and effects.hole"));
    v.put("V2b_two_reads_swapped_and", doc(o("seam", read(o("seam", q(Q1)), "Bool", "0.8"), "hole", read(o("hole", q(Q2)), "Bool", "0.8")),
        o(), "=effects.hole and effects.seam"));
    v.put("V2c_two_reads_renamed_defs", doc(o("aaa", read(o("seam", q(Q1)), "Bool", "0.8"), "zzz", read(o("hole", q(Q2)), "Bool", "0.8")),
        o("both", "=effects.aaa and effects.zzz"), "=features.both"));
    v.put("V3_one_question_conjoined_text", doc(o("both", read(o("both", q(Q1 + " AND " + Q2)), "Bool", "0.8")),
        o(), "=effects.both"));
    v.put("V1_tau_0.8137", doc(o("panel", read(o("seam", q(Q1), "hole", q(Q2)), o("Record", o("seam", "Bool", "hole", "Bool")), "0.8137")),
        o(), "=effects.panel.seam and effects.panel.hole"));
    v.put("V1_plus_dead_definition", doc(o("panel", read(o("seam", q(Q1), "hole", q(Q2)), o("Record", o("seam", "Bool", "hole", "Bool")), "0.8"),
        "unused", read(o("x", q("A very long unused question " + "lorem ipsum ".repeat(40))), "Bool", "0.8")),
        o(), "=effects.panel.seam and effects.panel.hole"));
    Path out = Paths.get(a[0]);
    Files.createDirectories(out);
    for (Map.Entry<String, Map<String, Object>> e : v.entrySet()) {
      Map<String, Object> d = ReachableDescription.describe(host.prepare(SourceDocument.of(e.getValue())).program);
      Files.writeString(out.resolve(e.getKey() + ".txt"), (String) d.get("canonical_description"));
    }
  }
}
