/* SFY08 passenger displays, JCM 2.3.0. */
var config = SCRIPT_INPUT;
var width = 2048, height = 350;
var teal = 0x399da5, ink = 0x293d43, muted = 0x639397, paper = 0xeaf3f3;
var mapColors={passedLine:0x9cafb5,passedFill:0xc6d5da,passedText:0x8c9fa6,
    futureLine:0x338f99,futureText:0x267e87,futureEnglish:0x4b8a91,
    currentRing:0xd83b49,currentFill:paper,currentText:0xc23b49};

function array(list) {
    var result = [];
    if (list) for (var i = 0; i < list.size(); i++) result.push(list.get(i));
    return result;
}
function names(s) {
    var parts = String(s || '').split('|');
    return [parts[0], parts.slice(1).join(' / ')];
}
function rect(g, x, y, w, h, color, radius) {
    g.setColor(new java.awt.Color(color & 0xffffff));
    g.fillRoundRect(Math.round(x), Math.round(y), Math.round(w), Math.round(h), radius || 0, radius || 0);
}
function label(g, s, x, y, size, color, max, centered, bold) {
    if (!s) return;
    g.setFont(new java.awt.Font('Microsoft YaHei', bold===undefined?(size>=30?1:0):(bold?1:0), size));
    g.setColor(new java.awt.Color(color & 0xffffff));
    var w = g.getFontMetrics().stringWidth(String(s));
    var ratio = Math.min(1, max / Math.max(1, w));
    var matrix = g.getTransform();
    g.translate(centered ? x - w * ratio / 2 : x, y);
    g.scale(ratio, 1);
    g.drawString(String(s), 0, 0);
    g.setTransform(matrix);
}
function station(g, s, x, y, size, max, centered, cnColor, enColor) {
    var pair = names(s);
    label(g, pair[0], x, y, size, cnColor===undefined?ink:cnColor, max, centered);
    label(g, pair[1], x, y + Math.round(size * .63), Math.max(12, Math.round(size * .43)), enColor===undefined?muted:enColor, max, centered);
}
function snapshot(v) {
    var raw = v.getThisRouteStops(), stops = array(raw);
    if (!v.isOnRoute() || !stops.length) return {stops: []};
    var progress = v.getRailProgress(), nearest = 0, distance = Infinity;
    stops.forEach(function (stop, i) {
        var gap = Math.abs(stop.distance - progress);
        if (stop.distance >= 0 && gap < distance) { distance = gap; nearest = i; }
    });
    var arrived = Math.abs(v.getSpeedMs()) < .6 && distance < 6 &&
        (v.getDoorValue() > .015 || (v.getTotalDwellTime() > 0 && distance < 1.5));
    var next = Number(v.getNextStopIndex(raw, .5));
    var index = arrived ? nearest : Math.max(0, Math.min(stops.length - 1, isFinite(next) ? next : 0));
    var active = stops[index];
    var stopNames = stops.map(function (stop) {
        return stop.station ? String(stop.station.getName()) : String(stop.name || '');
    });
    // Preserve stop occurrences and their own progress/transfer metadata, including turnbacks.
    var circularState=active.route && active.route.getCircularState ? String(active.route.getCircularState()) : 'NONE';
    var direction=circularState==='CLOCKWISE'?'顺时针|CLOCKWISE':circularState==='ANTICLOCKWISE'?'逆时针|ANTICLOCKWISE':'';
    return {stops: stopNames, index: index, arrived: arrived, circular:!!direction,direction:direction,
        distance: distance,
        destination: String(stopNames[stopNames.length - 1] || active.destinationName || ''),
        interchanges: stops.map(function(stop){return array(stop.routeInterchanges).map(function(r){return {name:String(r.name),color:Number(r.color)};});}),
        transfers: array(active.routeInterchanges).slice(0,4).map(function(route){return {name:String(route.name),color:Number(route.color)};})};

}
function prohibition(g, cx, cy, radius) {
    g.setColor(new java.awt.Color(0xd83545));
    g.setStroke(new java.awt.BasicStroke(Math.max(2, radius*.09), java.awt.BasicStroke.CAP_ROUND, java.awt.BasicStroke.JOIN_ROUND));
    g.drawOval(Math.round(cx-radius), Math.round(cy-radius), Math.round(radius*2), Math.round(radius*2));
    var d=radius*.69;
    g.drawLine(Math.round(cx-d),Math.round(cy-d),Math.round(cx+d),Math.round(cy+d));
}
function parkingIcon(g) {
    g.setColor(new java.awt.Color(0xe1f3f1));
    g.setStroke(new java.awt.BasicStroke(5));
    g.drawRoundRect(105,54,110,124,16,16);
    label(g,'P',143,153,90,paper,70,true);
    // Front view of a rail vehicle, including destination, windscreen, lamps and rails.
    rect(g,171,111,45,55,paper,14);
    rect(g,181,114,24,5,teal,4);
    rect(g,176,122,35,24,teal,4);
    g.setColor(new java.awt.Color(teal));
    g.fillOval(176,151,6,6);g.fillOval(205,151,6,6);
    g.setColor(new java.awt.Color(paper));
    g.setStroke(new java.awt.BasicStroke(3));
    g.drawLine(181,165,174,177);g.drawLine(205,165,212,177);
    g.drawLine(178,172,208,172);g.drawLine(174,177,212,177);
}
function doorIcon(g, x, mode) {
    rect(g, x, 98, 290, 225, paper, 14);
    x+=17;
    var color = mode === 'this' || mode === 'both' ? teal : 0x80999d;
    if (mode === 'other') {
        // A compact prohibited-door pictogram, not a circle around the entire door pair.
        rect(g,x+94,139,68,69,0xbadbdc,5);
        for (var j=0;j<2;j++) {
            rect(g,x+105+j*25,150,22,45,0x6b9da4,3);
            rect(g,x+109+j*25,155,14,20,0xeaf3f2,2);
        }
        prohibition(g,x+128,173,25);
    } else {
        for (var i = 0; i < 2; i++) {
            var left = x + 73 + i * 58;
            rect(g, left, 136, 49, 83, color, 3);
            rect(g, left + 7, 144, 35, 36, 0xcae3e5, 2);
            label(g, i ? '→' : '←', left + 24, 207, 22, paper, 30, true);
        }
    }
    var cn = {this:'本侧开门',other:'对侧开门',both:'两侧开门',unknown:'请留意开门方向'};
    var en = {this:'Doors open on this side',other:'Doors open on the other side',both:'Doors open on both sides',unknown:'Check the platform side'};
    label(g, cn[mode], x + 128, 254, 27, ink, 250, true);
    label(g, en[mode], x + 128, 278, 16, ink, 250, true);
}
function header(g, data) {
    rect(g, 0, 0, width, 66, teal);
    rect(g, 16, 9, 205, 48, paper, 6);
    label(g, '济南地铁', 28, 35, 25, ink, 180, false);
    label(g, 'JINAN METRO', 29, 51, 12, ink, 180, false);
    label(g, '济阳线', 242, 32, 26, paper, 170, false);
    label(g, 'JIYANG LINE', 242, 52, 13, paper, 170, false);
    if (data.circular) {
        stationHeader(g,data.direction,1710);
    } else if (data.stops.length) {
        stationHeader(g, data.stops[0], 1520);
        label(g, '››››', 1660, 38, 29, 0xb6e5e4, 100, true);
        stationHeader(g, data.destination, 1815);
    }
    var date = new Date();
    label(g, ('0'+date.getHours()).slice(-2)+':'+('0'+date.getMinutes()).slice(-2), 1980, 29, 26, paper, 118, true);
    label(g, ('0'+(date.getMonth()+1)).slice(-2)+'-'+('0'+date.getDate()).slice(-2)+' 星期'+'日一二三四五六'.charAt(date.getDay()), 1980, 51, 13, paper, 118, true);
}
function stationHeader(g, text, x) {
    label(g, names(text)[0], x, 28, 20, paper, 180, true);
    label(g, names(text)[1], x, 48, 10, paper, 180, true);
}
function paint(g, data, mode) {
    g.setRenderingHint(java.awt.RenderingHints.KEY_ANTIALIASING, java.awt.RenderingHints.VALUE_ANTIALIAS_ON);
    // Subtle white-to-ice background, as on the actual passenger display.
    g.setPaint(new java.awt.GradientPaint(0, 50, new java.awt.Color(0xeaf2f4), 0, height, new java.awt.Color(0xb4d3de)));
    g.fillRect(0, 0, width, height);
    if (data.temporary) {
        rect(g, 0, 0, width, height, teal);
        rect(g, 320, 46, 1680, 258, paper, 22);
        parkingIcon(g);
        label(g, '临时停车', 160, 257, 42, paper, 290, true);
        label(g, '各位乘客请注意，因等待交通信号临时停车，请耐心等待，', 370, 123, 37, teal, 1560, false);
        label(g, '谢谢配合。', 370, 178, 37, teal, 1560, false);
        label(g, 'Attention please! The train is temporarily stopped for waiting at traffic signals. Please wait', 370, 232, 25, teal, 1560, false);
        label(g, 'patiently. Thank you for your cooperation.', 370, 271, 25, teal, 1560, false);
        return;
    }
    header(g, data);
    if (!data.stops.length) {
        station(g, '济阳线|JIYANG LINE', width/2, 193, 48, 1000, true);
        return;
    }
    if (data.arrived) {
        // The pale station panel rises into the teal header, matching the real LCD silhouette.
        var field=new java.awt.geom.Path2D.Double();
        field.moveTo(565,249);field.lineTo(565,66);field.lineTo(580,28);field.quadTo(584,15,598,15);
        field.lineTo(1388,15);field.quadTo(1402,15,1406,28);field.lineTo(1418,65);
        field.lineTo(1472,65);field.lineTo(1472,249);field.quadTo(1472,272,1452,272);
        field.lineTo(585,272);field.quadTo(565,272,565,249);
        g.setColor(new java.awt.Color(paper));g.fill(field);
        doorIcon(g, 100, mode);
        doorIcon(g, width-390, mode);
        label(g, '当前站', width/2-60, 103, 31, ink, 200, true,false);
        label(g, 'Current Station', width/2+102, 103, 20, ink, 200, true);
        var pair=names(data.stops[data.index]);
        label(g,pair[0],width/2,205,43,teal,848,true,false);
        label(g,pair[1],width/2,237,19,muted,848,true);
        data.transfers.forEach(function (route, i) {
            var x = width/2+(i-(data.transfers.length-1)/2)*243;
            rect(g, x-116, 286, 232, 38, route.color || teal, 3);
            label(g, '换乘'+names(route.name)[0].replace(/^.*?换乘/, ''), x, 314, 24, paper, 218, true);
        });
        return;
    }
    rect(g, 455, 1, 720, 75, paper, 14);
    label(g, '下一站', 492, 31, 25, ink, 145, false);
    label(g, 'Next Station', 492, 55, 14, ink, 145, false);
    station(g, data.stops[data.index], 658, 35, 32, 500, false);
    rect(g, 1185, 8, 210, 50, paper, 8);
    var doorText = {this:'本侧开门',other:'对侧开门',both:'两侧开门',unknown:'请留意开门方向'};
    if (mode === 'other') prohibition(g,1209,32,12);
    label(g, doorText[mode], mode === 'other' ? 1310 : 1290, 32, 22, teal, mode === 'other' ? 150 : 194, true);
    label(g, 'Please check door side', 1290, 50, 12, muted, 194, true);
    routeMap(g,data);
}
function mapLayout(data) {
    var n=data.stops.length,closing=data.circular&&n>2&&data.stops[0]===data.stops[n-1];
    var mapCount=closing?n-1:n,loop=!!data.circular&&mapCount>1;
    var count=loop?mapCount:Math.min(mapCount,22),rows=loop||count>11?2:1;
    var start=loop?0:Math.max(0,Math.min(data.index-4,mapCount-count));
    var upper=rows===1?count:Math.ceil(count/2),lower=count-upper,pts=[];
    for(var j=0;j<count;j++) {
        var row=rows===1||j<upper?0:1,k=row?j-upper:j,rc=row?lower:upper;
        var x=rc===1?1024:170+1708*k/(rc-1);
        if(row)x=2048-x;
        if(loop&&names(data.direction)[0]==='逆时针')x=2048-x;
        pts.push({index:start+j,x:x,y:rows===1?211:row?263:153,row:row});
    }
    return {points:pts,loop:loop,rows:rows,columns:upper,active:closing&&data.index===n-1?0:data.index};
}
function routeMap(g,data) {
    var layout=mapLayout(data),pts=layout.points;
    g.setStroke(new java.awt.BasicStroke(7,java.awt.BasicStroke.CAP_ROUND,java.awt.BasicStroke.JOIN_ROUND));
    for(var j=0;j<pts.length-(layout.loop?0:1);j++) {
        var a=pts[j],b=pts[(j+1)%pts.length],line=new java.awt.geom.Path2D.Double();line.moveTo(a.x,a.y);
        // Classify occurrences by route order, never station name or screen X.
        // A loop's closing edge is still ahead, even though it points back to index 0.
        var passed=b.index>a.index && b.index<data.index;
        g.setColor(new java.awt.Color(passed?mapColors.passedLine:mapColors.futureLine));
        if(a.row===b.row)line.lineTo(b.x,b.y);
        else {var edge=(a.x+b.x)/2<1024?65:1983;line.curveTo(edge,a.y,edge,b.y,b.x,b.y);}
        g.draw(line);
        if(layout.loop && a.row===b.row && Math.abs(b.x-a.x)>70) {
            var dir=b.x>a.x?1:-1,middle=(a.x+b.x)/2;
            g.setStroke(new java.awt.BasicStroke(3));
            g.setColor(new java.awt.Color(paper));
            for(var arrow=-1;arrow<=1;arrow++) {
                var xx=middle+arrow*11;
                g.drawLine(Math.round(xx-dir*4),a.y-5,Math.round(xx+dir*3),a.y);
                g.drawLine(Math.round(xx+dir*3),a.y,Math.round(xx-dir*4),a.y+5);
            }
            g.setStroke(new java.awt.BasicStroke(7,java.awt.BasicStroke.CAP_ROUND,java.awt.BasicStroke.JOIN_ROUND));
        }
    }
    pts.forEach(function(p,i) {
        var current=p.index===layout.active;
        var passed=!current && p.index<data.index;
        rect(g,p.x-13,p.y-13,26,26,current?(data.blinkOn===false?paper:mapColors.currentRing):passed?mapColors.passedLine:mapColors.futureLine,26);
        rect(g,p.x-11,p.y-11,22,22,current?mapColors.currentFill:passed?mapColors.passedFill:paper,22);
        var textY=layout.rows===1?(i%2===0?270:146):(p.row?307:109);
        station(g,data.stops[p.index],p.x,textY,layout.rows===1?25:22,layout.rows===1?Math.min(230,1708/Math.max(1,layout.columns-1)*1.65):Math.min(230,1708/Math.max(1,layout.columns-1)-10),true,
            current?mapColors.currentText:passed?mapColors.passedText:mapColors.futureText,
            current?mapColors.currentText:passed?mapColors.passedText:mapColors.futureEnglish);
        var routes=(data.interchanges||[])[p.index]||[],badgeY=layout.rows===1?p.y-43:p.row?p.y-40:p.y+20;
        routes.slice(0,3).forEach(function(route,k) {
            rect(g,p.x-25+k*32,badgeY,29,23,passed?mapColors.passedLine:(route.color||teal),6);
            label(g,names(route.name)[0].replace(/[^0-9]/g,''),p.x-10+k*32,badgeY+18,17,paper,26,true);
        });
    });
}
function headText(data) { return data.stops.length ? names(data.circular?data.direction:data.destination)[0] : '不载客'; }
function headLayout(g,text,now) {
    g.setFont(new java.awt.Font('Microsoft YaHei',0,70));
    var measured=g.getFontMetrics().stringWidth(String(text));
    var available=736, overflow=measured>available;
    return {width:measured,scroll:overflow,x:overflow ? 16-(now/1000*65)%(measured+90) : (768-measured)/2};
}
function paintHead(g,text,now) {
    rect(g,0,0,768,112,0x151d24);
    var layout=headLayout(g,text,now);
    g.setClip(16,0,736,112);
    g.setColor(new java.awt.Color(0xffc489));
    g.drawString(String(text),Math.round(layout.x),83);
    if(layout.scroll)g.drawString(String(text),Math.round(layout.x+layout.width+90),83);
    g.setClip(null);
    return layout;
}
function headCall(texture,vertices,sign) {
    function p(v){return new Vector3f(v[0]*sign,v[1]-1,v[2]*sign);}
    return QuadDrawCall.create('SFY08 destination').quad(p(vertices[0]),p(vertices[1]),p(vertices[2]),p(vertices[3])).texture(texture.identifier).renderType('LIGHT');
}
function platform(v, car, side, z) {
    var x = -side * 1.52;
    return v.isDoorOpenable(car, new Vector3f(x, .30, z - .60), new Vector3f(x, .35, z + .60));
}
function screen(texture, side, z) {
    var d = config.display;
    function point(dz, y) {
        var x = d.xAtBase - (y - d.baseY) * d.slope - d.inset;
        return new Vector3f(side * x, y - 1, z + dz);
    }
    var left = -side * d.halfWidth, right = -left;
    return QuadDrawCall.create('SFY08 passenger LCD').quad(
        point(left, d.top), point(left, d.bottom), point(right, d.bottom), point(right, d.top)
    ).texture(texture.identifier).renderType('LIGHT');
}
function create(ctx, state) {
    state.textures = {};
    state.draws = [];
    state.keys = {};
    state.last = 0;
    state.stoppedSince = 0;
    state.headDraws=[];state.headLast=0;state.headKey=null;state.glassDraws=[];
}
function render(ctx, state, v) {
    var now = Date.now();
    if (now - state.last >= 400) {
        state.last = now;
        var data = snapshot(v);
        // JCM 2.3.0 returns the current PathData dwellTime, often 0 on ordinary track.
        // It is not a negative-only 'off-platform' flag. Detect a sustained unscheduled stop.
        var stopped = data.stops.length && !data.arrived && isFinite(data.distance) && data.distance > 6 &&
            Math.abs(v.getSpeedMs()) < .05 && v.getDoorValue() <= .015;
        if (!stopped) state.stoppedSince = 0;
        else if (!state.stoppedSince) state.stoppedSince = now;
        data.temporary = !!state.stoppedSince && now-state.stoppedSince >= 8000;
        // Only the target outline blinks; the phase participates in the texture cache key.
        if(data.stops.length && !data.arrived && !data.temporary)data.blinkOn=Math.floor(now/800)%2===0;
        state.data=data;
        var cars = ctx.getMyCars(), draws = [], modes = {};
        state.headDraws=[];state.glassDraws=[];
        for (var i = 0; i < cars.length; i++) {
            var car = Number(cars[i]), id = String(v.getVehicleId(car));
            var centers = config.doorsById[id] || [];
            var sign = config.flipIds.indexOf(id) >= 0 ? -1 : 1;
            if(config.cabGlassById && config.cabGlassById[id]) {
                var panes=config.cabGlassById[id];
                for(var pane=0;pane<panes.length;pane++) {
                var glass=panes[pane];
                for(var face=0;face<2;face++) {
                    var vertices=face?glass.slice().reverse():glass;
                    function gp(v){return new Vector3f(v[0]*sign,v[1]-1,v[2]*sign);}
                    var call=QuadDrawCall.create('SFY08 cab door glass').quad(gp(vertices[0]),gp(vertices[1]),gp(vertices[2]),gp(vertices[3]))
                        .texture('mtr:jiyang/textures/atlas.png').uv(3904/4096,64/2048,3904/4096,64/2048).renderType('LIGHT_TRANSLUCENT');
                    state.glassDraws.push({car:car,call:call});
                }
                }
            }
            if(config.headFacesById && config.headFacesById[id]) {
                if(!state.headTexture)state.headTexture=new GraphicsTexture(768,112);
                state.headDraws.push({car:car,call:headCall(state.headTexture,config.headFacesById[id],sign)});
            }
            centers.forEach(function (center) {
                var z = center * sign;
                var left = data.arrived && platform(v, car, -1, z);
                var right = data.arrived && platform(v, car, 1, z);
                [-1, 1].forEach(function (side) {
                    var mode = 'unknown';
                    if (left && right) mode = 'both';
                    else if (left || right) mode = (side < 0 ? left : right) ? 'this' : 'other';
                    if (!state.textures[mode]) state.textures[mode] = new GraphicsTexture(width, height);
                    modes[mode] = true;
                    draws.push({car: car, call: screen(state.textures[mode], side, z)});
                });
            });
        }
        var key = JSON.stringify(data) + Math.floor(now/60000);
        Object.keys(modes).forEach(function (mode) {
            if (state.keys[mode] === key) return;
            var texture = state.textures[mode];
            paint(texture.graphics, data, mode);
            texture.upload();
            state.keys[mode] = key;
        });
        state.draws = draws;
    }
    if(state.headTexture && now-state.headLast>=100) {
        state.headLast=now;
        var text=headText(state.data||{stops:[]});
        var key=text+'|'+Math.floor(now/100);
        var layout=headLayout(state.headTexture.graphics,text,now);
        if(state.headKey!==text || layout.scroll){paintHead(state.headTexture.graphics,text,now);state.headTexture.upload();}
        state.headKey=text;
    }
    state.draws.concat(state.headDraws,state.glassDraws).forEach(function (draw) {
        var manager = ctx.getCarRenderManager(draw.car);
        if (manager) manager.draw(draw.call);
    });
}
function dispose(ctx, state) {
    Object.keys(state.textures).forEach(function (mode) { state.textures[mode].close(); });
    if(state.headTexture)state.headTexture.close();
}
