import java.util.zip.*;
import java.util.*;
public class InspectReferenceGeometry {
 public static void main(String[] args) throws Exception {
  try(var zip=new ZipFile(args[0])) {
   for(String name:new String[]{"assets/mtr/223/ct.obj","assets/mtr/223/zj.obj"}) {
    var entry=zip.getEntry(name);if(entry==null)continue;
    List<double[]> vertices=new ArrayList<>();String group="";Map<String,double[]> bounds=new LinkedHashMap<>();
    var text=new String(zip.getInputStream(entry).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);
    for(String line:text.split("\\R")) {
     if(line.startsWith("v ")){String[] bits=line.trim().split("\\s+");vertices.add(new double[]{Double.parseDouble(bits[1]),Double.parseDouble(bits[2]),Double.parseDouble(bits[3])});}
     else if(line.startsWith("g ")||line.startsWith("o "))group=line.substring(2).trim();
     else if(line.startsWith("f ")&&group.toLowerCase().contains("lfh")) {
      var box=bounds.computeIfAbsent(group,k->new double[]{1e9,1e9,1e9,-1e9,-1e9,-1e9,0});box[6]++;
      for(String token:line.substring(2).trim().split("\\s+")) {
       int i=Integer.parseInt(token.split("/")[0]);double[] v=vertices.get(i>0?i-1:vertices.size()+i);
       for(int j=0;j<3;j++){box[j]=Math.min(box[j],v[j]);box[j+3]=Math.max(box[j+3],v[j]);}
      }
     }
    }
    for(var b:bounds.entrySet())System.out.println(name+" "+b.getKey()+" bounding box and face count "+Arrays.toString(b.getValue()));
   }
  }
 }
}
