import java.nio.file.*;
import java.awt.image.BufferedImage;
import javax.imageio.ImageIO;
import com.lx862.mtrscripting.lib.org.mozilla.javascript.*;
public class TestLcd {
 public static void main(String[] args) throws Exception {
  Context cx=Context.enter();
  try {
   Scriptable scope=cx.initStandardObjects();
   cx.evaluateString(scope,"var SCRIPT_INPUT={};", "input",1,null);
   cx.evaluateString(scope,Files.readString(Path.of("assets/mtr/jiyang/scripts/lcd.js")),"lcd.js",1,null);
   cx.evaluateString(scope,"var sample={stops:['济南东站（济阳线）|JINANDONG RAILWAY STATION (JIYANG LINE)','崔寨|CUIZHAI','黄河会展中心|YELLOW RIVER CONVENTION CENTER','英才学院北校区|SHANDONG YINGCAI UNIVERSITY NORTH CAMPUS','清宁|QINGNING','花二庄北街|HUAERZHUANG BEIJIE','回河|HUIHE','新元学校|XINYUAN SCHOOL','济北小学|JIBEI PRIMARY SCHOOL','济阳区市民中心|JIYANG CITIZEN SERVICE CENTER','济阳北|JIYANG NORTH'],index:0,arrived:false,destination:'济阳北|JIYANG NORTH',transfers:[{name:'3号线',color:0x193c91},{name:'6号线',color:0x2c98ba}],interchanges:[[{name:'3号线',color:0x193c91},{name:'6号线',color:0x2c98ba}]]};", "fixture",1,null);
   cx.evaluateString(scope,"var referenceSample=JSON.stringify(sample);", "save fixture",1,null);
   for(String mode:new String[]{"route","progress","progress_off","repeated","arrived","other","temporary","two_rows","clockwise","anticlockwise"}) {
    BufferedImage im=new BufferedImage(2048,350,BufferedImage.TYPE_INT_RGB);
    var g=im.createGraphics();
    ScriptableObject.putProperty(scope,"testGraphics",Context.javaToJS(g,scope));
    cx.evaluateString(scope,"sample=JSON.parse(referenceSample);sample.arrived="+(mode.equals("arrived")||mode.equals("other"))+";sample.temporary="+mode.equals("temporary")+";",mode,1,null);
    if(mode.equals("two_rows"))cx.evaluateString(scope,"sample.stops=[];for(var i=0;i<20;i++)sample.stops.push('站点'+(i+1)+'|STATION '+(i+1));sample.index=13;",mode,1,null);
    if(mode.equals("progress"))cx.evaluateString(scope,"sample.index=4;",mode,1,null);
    if(mode.equals("progress_off"))cx.evaluateString(scope,"sample.index=4;sample.blinkOn=false;",mode,1,null);
    if(mode.equals("repeated"))cx.evaluateString(scope,"sample.stops=['甲站|A','乙站|B','甲站|A','乙站|B','甲站|A','乙站|B','甲站|A'];sample.index=1;",mode,1,null);
    if(mode.equals("clockwise")||mode.equals("anticlockwise"))cx.evaluateString(scope,"sample.circular=true;sample.direction='"+(mode.equals("clockwise")?"顺时针|CLOCKWISE":"逆时针|ANTICLOCKWISE")+"';sample.index=4;sample.stops.push(sample.stops[0]);",mode,1,null);
    cx.evaluateString(scope,"paint(testGraphics,sample,'"+(mode.equals("other")?"other":"this")+"');",mode,1,null);
    ScriptableObject.putProperty(scope,"renderedImage",Context.javaToJS(im,scope));
    if(mode.equals("progress"))cx.evaluateString(scope,"if((renderedImage.getRGB(255,211)&0xffffff)!==mapColors.passedLine)throw new Error('passed segment is not gray');if((renderedImage.getRGB(938,211)&0xffffff)!==mapColors.futureLine)throw new Error('remaining segment is not teal');if((renderedImage.getRGB(170,211)&0xffffff)!==mapColors.passedFill)throw new Error('passed node');if((renderedImage.getRGB(853,211)&0xffffff)!==paper)throw new Error('active node must be empty');if((renderedImage.getRGB(864,211)&0xffffff)!==mapColors.currentRing)throw new Error('active outline must be red');if((renderedImage.getRGB(1024,211)&0xffffff)!==paper)throw new Error('future node');", "progress pixels",1,null);
    if(mode.equals("two_rows"))cx.evaluateString(scope,"if((renderedImage.getRGB(1593,263)&0xffffff)!==mapColors.passedLine)throw new Error('second row passed segment');if((renderedImage.getRGB(1403,263)&0xffffff)!==mapColors.futureLine)throw new Error('second row future segment');", "two row colors",1,null);
    if(mode.equals("progress_off"))cx.evaluateString(scope,"if((renderedImage.getRGB(864,211)&0xffffff)!==paper || (renderedImage.getRGB(853,211)&0xffffff)!==paper)throw new Error('off phase must be empty, not pink');if((renderedImage.getRGB(255,211)&0xffffff)!==mapColors.passedLine || (renderedImage.getRGB(938,211)&0xffffff)!==mapColors.futureLine)throw new Error('blinking changed route progress colors');", "blink off pixels",1,null);
    if(mode.equals("repeated"))cx.evaluateString(scope,"if((renderedImage.getRGB(170,211)&0xffffff)!==mapColors.passedFill || (renderedImage.getRGB(739,211)&0xffffff)!==paper)throw new Error('same-name occurrences must have different passage states');", "repeated stop colors",1,null);
    if(mode.equals("clockwise")||mode.equals("anticlockwise"))cx.evaluateString(scope,"var ps=mapLayout(sample).points;var a=ps[ps.length-1],b=ps[0];var edge=(a.x+b.x)/2<1024?65:1983;var x=.125*a.x+.75*edge+.125*b.x;var y=(a.y+b.y)/2;if((renderedImage.getRGB(Math.round(x),Math.round(y))&0xffffff)!==mapColors.futureLine)throw new Error('closing edge must remain ahead');", "circular closure color",1,null);
    g.dispose();ImageIO.write(im,"png",Path.of("preview/v8_lcd_"+mode+".png").toFile());
   }
   for(String mode:new String[]{"short","long","idle"}) {
    BufferedImage im=new BufferedImage(768,112,BufferedImage.TYPE_INT_RGB);var g=im.createGraphics();
    ScriptableObject.putProperty(scope,"testGraphics",Context.javaToJS(g,scope));
    String text=mode.equals("short")?"济阳北":mode.equals("long")?"这是一个需要滚动显示的超长终点站名称":"不载客";
    ScriptableObject.putProperty(scope,"headFixture",text);
    cx.evaluateString(scope,"var result=paintHead(testGraphics,headFixture,1000);if(result.scroll !== (String(headFixture).length>12))throw new Error('head scroll policy');var later=headLayout(testGraphics,headFixture,2000);if((result.x!==later.x)!==result.scroll)throw new Error('short head label moves');", "head test",1,null);
    g.dispose();ImageIO.write(im,"png",Path.of("preview/v8_head_"+mode+".png").toFile());
   }
   cx.evaluateString(scope,Files.readString(Path.of("source/test_lcd.js")),"test_lcd.js",1,null);
   System.out.println("JCM bundled Rhino: LCD render and state checks PASS");
  } finally {Context.exit();}
 }
}
