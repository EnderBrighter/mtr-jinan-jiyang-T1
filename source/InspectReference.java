import java.util.zip.*;
import java.nio.file.*;
public class InspectReference {
 public static void main(String[] args) throws Exception {
  try(var z=new ZipFile(args[0])) {
   for(String n:new String[]{"assets/mtr/mtr_custom_resources.json","assets/mtr/led.js","assets/mtr/led_241.js"}) {
    var e=z.getEntry(n);if(e==null)continue;
    var t=new String(z.getInputStream(e).readAllBytes(),java.nio.charset.StandardCharsets.UTF_8);
    if(n.endsWith("mtr_custom_resources.json"))System.out.println(t);
    else for(String line:t.split("\\R"))if(line.matches("(?i).*(conn|gangway|draw|model|include).*"))System.out.println(n+": "+line);
   }
  }
 }
}
