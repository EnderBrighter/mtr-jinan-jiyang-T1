function assert(ok, name) { if(!ok) throw new Error(name); }
function list(a) { return {size:function(){return a.length;},get:function(i){return a[i];}}; }
var stop={distance:100,station:{getName:function(){return '测试站|Test';}},destinationName:'终点|End',routeInterchanges:list([])};
var v={getThisRouteStops:function(){return list([stop]);},isOnRoute:function(){return true;},getRailProgress:function(){return 100;},getSpeedMs:function(){return 0;},getDoorValue:function(){return 1;},getTotalDwellTime:function(){return 20000;},getNextStopIndex:function(){return 0;}};
assert(snapshot(v).arrived,'station arrival');
v.getRailProgress=function(){return 40;};v.getDoorValue=function(){return 0;};v.getTotalDwellTime=function(){return 0;};
assert(!snapshot(v).arrived,'off-platform stop is not arrival');
var clock=10000;Date.now=function(){return clock;};
var lastSnap, originalSnapshot=snapshot; snapshot=function(v){lastSnap=originalSnapshot(v);return lastSnap;};
var ctx={getMyCars:function(){return [];}};var state={};create(ctx,state);
render(ctx,state,v);assert(state.stoppedSince===10000,'temporary stop starts timer');assert(!lastSnap.temporary,'no premature temporary page');
clock=19000;render(ctx,state,v);assert(state.stoppedSince===10000,'temporary stop persists');assert(lastSnap.temporary,'temporary page after 8 seconds');
v.getSpeedMs=function(){return 1;};clock=20000;render(ctx,state,v);assert(state.stoppedSince===0,'motion clears timer');assert(!lastSnap.temporary,'motion clears temporary page');
v.getSpeedMs=function(){return 0;};v.getRailProgress=function(){return 100;};v.getDoorValue=function(){return 1;};v.getTotalDwellTime=function(){return 20000;};clock=30000;render(ctx,state,v);assert(lastSnap.arrived && !lastSnap.temporary,'normal station stop stays arrival page');
v.isOnRoute=function(){return false;};assert(snapshot(v).stops.length===0,'off-route clear');

assert(headText({stops:[]})==='不载客','no generic line-name fallback');
assert(headText({stops:['甲'],destination:'乙|End'})==='乙','head destination');

// Integration fixture exercises both cab destination and passenger quads.
var drawn=[];
function Vector3f(x,y,z){this.x=x;this.y=y;this.z=z;}
var QuadDrawCall={create:function(name){return {name:name,quad:function(a,b,c,d){this.vertices=[a,b,c,d];return this;},texture:function(t){this.tex=t;return this;},uv:function(){return this;},renderType:function(t){this.type=t;return this;}};}};
function GraphicsTexture(w,h){this.image=new java.awt.image.BufferedImage(w,h,1);this.graphics=this.image.createGraphics();this.identifier='fixture';this.upload=function(){};this.close=function(){this.graphics.dispose();};}
config={doorsById:{fixture:[-1.5,2.5]},flipIds:['fixture'],headFacesById:{fixture:[[.51,3.17,-5.1],[.51,3.01,-5.1],[-.51,3.01,-5.1],[-.51,3.17,-5.1]]},display:{xAtBase:1.14,baseY:2.42,slope:.09/.37,inset:.012,halfWidth:.975,top:2.765,bottom:2.435}};
v.getVehicleId=function(){return 'fixture';};v.isDoorOpenable=function(){return false;};
ctx={getMyCars:function(){return [0];},getCarRenderManager:function(){return {draw:function(call){drawn.push(call);}};}};
state={};create(ctx,state);clock=40000;render(ctx,state,v);
assert(drawn.length===5,'four passenger panels and a cab destination');
assert(state.headKey==='不载客','idle head destination');
assert(state.headDraws[0].call.vertices[0].z>0,'leading head uses same orientation as passenger panels');
v.isOnRoute=function(){return true;};clock=41000;render(ctx,state,v);assert(state.headKey==='测试站','active head destination');
// Repeated route occurrences are intentional and must retain their active index.
var stopB={distance:200,station:{getName:function(){return '乙站|B';}},destinationName:'乙站|B',routeInterchanges:list([])};
v.getThisRouteStops=function(){return list([stop,stopB,stop,stopB]);};v.getRailProgress=function(){return 180;};v.getSpeedMs=function(){return 1;};v.getNextStopIndex=function(){return 3;};
var board=snapshot(v);assert(board.stops.length===4 && board.index===3,'raw repeated occurrences retained');
assert(mapLayout(board).points.length===4,'all short-route occurrences drawn');
var longRoute={stops:[],index:17};for(var i=0;i<28;i++)longRoute.stops.push('站'+i);
var ml=mapLayout(longRoute);assert(ml.rows===2&&ml.points.length===22,'long route uses two rows');
assert(ml.points.some(function(p){return p.index===17;}),'window contains active occurrence');
var loop={stops:['甲','乙','丙','丁','甲'],index:4,circular:true,direction:'顺时针'};
var ring=mapLayout(loop);assert(loop.stops.length===5&&ring.loop&&ring.points.length===4&&ring.active===0,'closed loop preserves raw data');
loop.direction='逆时针';var reverse=mapLayout(loop);assert(reverse.points[0].x>reverse.points[1].x,'counterclockwise map flow');
stop.route={getCircularState:function(){return 'ANTICLOCKWISE';}};v.getNextStopIndex=function(){return 0;};
assert(snapshot(v).circular&&snapshot(v).direction.indexOf('逆时针')===0,'actual route circular state');
config.cabGlassById={fixture:[[[0,0,0],[1,0,0],[1,1,0],[0,1,0]],[[2,0,0],[3,0,0],[3,1,0],[2,1,0]]]};
clock=42000;drawn=[];render(ctx,state,v);assert(drawn.length===9&&state.glassDraws.length===4,'glass uses the quad renderer');
assert(state.glassDraws[0].call.type==='LIGHT_TRANSLUCENT','cab glass uses the non-depth-writing light translucent layer');
// Zero and positive path dwell values must not suppress off-station temporary stops.
v.getThisRouteStops=function(){return list([stop]);};v.getRailProgress=function(){return 40;};v.getSpeedMs=function(){return 0;};v.getDoorValue=function(){return 0;};
for(var dwell=0;dwell<=20000;dwell+=20000) {
 v.getTotalDwellTime=(function(t){return function(){return t;};})(dwell);
 state.stoppedSince=0;clock+=1000;render(ctx,state,v);clock+=8100;render(ctx,state,v);
 assert(state.data.temporary,'temporary stop must not depend on negative dwell');
 v.getDoorValue=function(){return 1;};clock+=500;render(ctx,state,v);assert(!state.data.temporary,'opening door clears temporary stop');
 v.getDoorValue=function(){return 0;};
}
v.getSpeedMs=function(){return 1;};v.getTotalDwellTime=function(){return 0;};
clock=Math.ceil((clock+1600)/1600)*1600;render(ctx,state,v);
assert(state.data.blinkOn===true,'outline on phase');
var onKey=state.keys.unknown;
assert((state.textures.unknown.image.getRGB(1035,211)&0xffffff)===mapColors.currentRing,'runtime red outline');
clock+=800;render(ctx,state,v);
assert(state.data.blinkOn===false&&state.keys.unknown!==onKey,'blink invalidates static display cache');
assert((state.textures.unknown.image.getRGB(1035,211)&0xffffff)===paper,'runtime outline disappears, interior stays empty');
dispose(ctx,state);
