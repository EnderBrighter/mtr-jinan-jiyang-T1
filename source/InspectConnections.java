import java.util.zip.*;
public class InspectConnections {
 public static void main(String[] args) throws Exception {
  try(var z=new ZipFile(args[0])) {
   for(String n:new String[]{"assets/mtr/226.json","assets/mtr/223.json","assets/mtr/241.json","assets/mtr/crt28.json"}) {
    var e=z.getEntry(n);if(e==null)continue;
    var t=new String(z.getInputStream(e).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);
    System.out.println(n+" "+t.substring(0,Math.min(22000,t.length())));
   }
  }
 }
}
