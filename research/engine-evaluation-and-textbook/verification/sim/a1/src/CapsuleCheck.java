import dsl.engine.*;
import dsl.provider.ChoiceDecoder;
import dsl.runtime.codec.Trees;
import java.math.*;
import java.util.*;

/** Prints random capsule decodes from the real ChoiceDecoder as TSV for cross-checking a port. */
public class CapsuleCheck {
  static Map<String, Object> o(Object... kv) { return Trees.object(kv); }
  public static void main(String[] a) {
    Random rng = new Random(42);
    String[] names = {"t", "v", "l1", "l2", "c1", "c2"};
    Map<String, Object> qs = new LinkedHashMap<>(); Map<String, Type> fields = new LinkedHashMap<>();
    for (String n : names) {
      qs.put(n, o("type", "choice", "instructions", n, "criteria", o("yes", "y", "no", "n", "unknown", "u")));
      fields.put(n, Type.BOOL);
    }
    Type ret = Type.record(fields);
    for (int k = 0; k < 20000; k++) {
      BigDecimal floor = dec(rng, 0, 100), slack = dec(rng, 0, 50), pen = dec(rng, 0, 200),
          up = dec(rng, 0, 100), noT = dec(rng, 30, 100), tau = dec(rng, 0, 100);
      Map<String, Object> spec = o("prerequisites", List.of("v"), "ladder", List.of("l1", "l2"),
          "confounders", List.of("c1", "c2"), "prerequisite_floor", floor, "monotonic_slack", slack,
          "penalty", pen, "unknown_penalty", up, "no_threshold", noT);
      ChoiceDecoder d = new ChoiceDecoder("example-model@1", qs, ret,
          o("mode", "factor_capsule@1", "thresholds", o("tau_choice", tau), "capsules", o("t", spec)));
      Map<String, Object> raw = new LinkedHashMap<>(); StringBuilder line = new StringBuilder();
      line.append(floor).append(' ').append(slack).append(' ').append(pen).append(' ').append(up).append(' ').append(noT).append(' ').append(tau);
      for (String n : names) {
        int y = rng.nextInt(101), u = rng.nextInt(101 - y), no = 100 - y - u;
        if (rng.nextInt(4) == 0) { y = 100 - rng.nextInt(8); u = 0; no = 100 - y; }
        raw.put(n, o("probabilities", o("yes", BigDecimal.valueOf(y, 2), "no", BigDecimal.valueOf(no, 2), "unknown", BigDecimal.valueOf(u, 2))));
        line.append(' ').append(y).append(' ').append(no).append(' ').append(u);
      }
      Value v = d.decode(raw).fields().get("t");
      System.out.println(line + "\t" + (v.known() ? v.payload().toString() : v.state().wireName));
    }
  }
  static BigDecimal dec(Random r, int lo, int hi) { return BigDecimal.valueOf(lo + r.nextInt(hi - lo + 1), 2); }
}
