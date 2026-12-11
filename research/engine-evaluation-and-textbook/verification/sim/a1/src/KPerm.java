import dsl.provider.*;
import dsl.runtime.codec.Trees;
import dsl.runtime.ir.ReachableDescription;
import dsl.runtime.source.SourceDocument;
import java.nio.file.*;
import java.util.*;

/** K spread under 24 random orderings of six `or` operands (read-only harness). */
public class KPerm {
  public static void main(String[] a) throws Exception {
    ProviderHost host = new ProviderHost(new ProviderRegistry(List.of(new JevProviderAdapter((r, b, c) -> null, h -> null))));
    String[] parts = {"sleeve seam split", "front panel hole", "collar stain", "zipper teeth missing", "button detached", "hem unravelled"};
    Path out = Paths.get(a[0]); Files.createDirectories(out);
    Random rng = new Random(1);
    for (int p = 0; p < 24; p++) {
      Map<String, Object> effects = new LinkedHashMap<>();
      List<String> refs = new ArrayList<>();
      for (int i = 0; i < parts.length; i++) {
        effects.put("r" + i, KDemo.read(Trees.object("q" + i, KDemo.q("Is there a visible " + parts[i] + " in the photo?")), "Bool", "0.8"));
        refs.add("effects.r" + i);
      }
      if (p > 0) Collections.shuffle(refs, rng);
      Map<String, Object> doc = KDemo.doc(effects, Trees.object(), "=" + String.join(" or ", refs));
      Map<String, Object> d = ReachableDescription.describe(host.prepare(SourceDocument.of(doc)).program);
      Files.writeString(out.resolve(String.format("perm%02d.txt", p)), (String) d.get("canonical_description"));
    }
  }
}
