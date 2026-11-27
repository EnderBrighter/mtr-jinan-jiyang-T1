import java.nio.file.*;
import org.mtr.core.serializer.JsonReader;
import org.mtr.mod.resource.BlockbenchModel;
public class CheckNative {
 public static void main(String[] args) throws Exception {
  for(String s:args) {
   BlockbenchModel m=new BlockbenchModel(JsonReader.parse(Files.readString(Path.of(s))));
   if(m.getElements().isEmpty()||m.getOutlines().isEmpty())throw new IllegalStateException(s);
   System.out.println(s+": "+m.getElements().size()+" elements; "+m.getOutlines().size()+" groups; MTR Blockbench parser PASS");
  }
 }
}
