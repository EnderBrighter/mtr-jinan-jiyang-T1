import java.nio.file.*;
import org.mtr.core.serializer.JsonReader;
import org.mtr.core.data.VehicleCar;

public class CheckPoseAnchors {
 public static void main(String[] args) throws Exception {
  var root=JsonReader.parse(Files.readString(Path.of("assets/mtr/mtr_custom_resources.json")));
  int[] count={0};
  root.iterateReaderArray("vehicles",()->{},r->{
   VehicleCar car=new VehicleCar(r.getString("id",""),r.getDouble("length",0),r.getDouble("width",0),
    r.getDouble("bogie1Position",0),r.getDouble("bogie2Position",0),r.getDouble("couplingPadding1",0),r.getDouble("couplingPadding2",0));
   if(car.hasOneBogie||car.getBogie1Position()>=car.getBogie2Position()||car.getLength()!=12)
    throw new IllegalStateException("Invalid native attitude anchors: "+car.getVehicleId());
   count[0]++;
   System.out.println(car.getVehicleId()+": native hasOneBogie=false, anchors "+car.getBogie1Position()+", "+car.getBogie2Position());
  });
  if(count[0]!=3)throw new IllegalStateException("Wrong car count");
 }
}
