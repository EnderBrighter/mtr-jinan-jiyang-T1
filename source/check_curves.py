"""Reproduce MTR 4.0.5 Vehicle/PositionAndRotation planar rail-sample poses.

This checks resource-pack geometry, not the running Minecraft renderer.
The equal-anchor branch uses the tangent at that SINGLE bogie; distinct anchors
use their chord and shift from the anchors' midpoint to the body centre.
"""
import json, math, pathlib
import numpy as np

ROOT=pathlib.Path(__file__).resolve().parents[1]
OLD=[(-3.8,-3.8),(-4.85,4.85),(3.8,3.8)]

def track(s,radius,sign=1,transition=False):
    if math.isinf(radius):return np.array([0.,s]),np.array([0.,1.])
    end=radius*math.pi/3
    if transition and s<0:return np.array([0.,s]),np.array([0.,1.])
    q=min(s,end) if transition else s
    angle=q/radius
    p=np.array([sign*radius*(1-math.cos(angle)),radius*math.sin(angle)])
    axis=np.array([sign*math.sin(angle),math.cos(angle)])
    if transition and s>end:p+=(s-end)*axis
    return p,axis

def pose(centre,anchors,radius,sign=1,transition=False):
    a,b=anchors
    pa,axis=track(centre+a,radius,sign,transition)
    if a==b:return pa-a*axis,axis
    pb,_=track(centre+b,radius,sign,transition)
    axis=(pb-pa)/np.linalg.norm(pb-pa)
    return (pa+pb)/2-(a+b)/2*axis,axis

def joints(poses,offset=.265,width=2.583):
    result=[]
    for (a,v),(b,w) in zip(poses,poses[1:]):
        axis=(v+w)/np.linalg.norm(v+w);normal=np.array([axis[1],-axis[0]])
        left=a+(6-offset)*v;right=b-(6-offset)*w
        delta=right-left
        na=np.array([v[1],-v[0]]);nb=np.array([w[1],-w[0]])
        lengths=[float((delta+x*(nb-na))@axis) for x in [-width/2,width/2]]
        result.append({'shear':float(delta@normal),'gap':float(delta@axis),
                       'minimum_side_gap':min(lengths),
                       'yaw_degrees':math.degrees(math.acos(float(np.clip(v@w,-1,1))))})
    return result

def check():
    reg=json.loads((ROOT/'assets/mtr/mtr_custom_resources.json').read_text(encoding='utf-8'))
    vehicles=reg['vehicles'];anchors=[(v['bogie1Position'],v['bogie2Position']) for v in vehicles]
    assert anchors==[(-3.8,4.75),(-4.85,4.85),(-4.75,3.8)]
    assert not vehicles[0]['bogie2Models'] and not vehicles[2]['bogie1Models']
    assert sum(bool(v[k]) for v in vehicles for k in ['bogie1Models','bogie2Models'])==4
    old=joints([pose(6+12*i,b,68) for i,b in enumerate(OLD)])
    new=joints([pose(6+12*i,b,68) for i,b in enumerate(anchors)])
    assert max(abs(j['shear']) for j in old)>.60
    assert max(abs(j['shear']) for j in new)<.003
    report={'method':'MTR 4.0.5 planar pose formula; analytic check, not in-game acceptance',
            'old_R68':old,'new_R68':new,'transition_samples':0,
            'maximum_transition_shear_m':0.,'minimum_connection_side_gap_m':999.}
    for radius in [50,68,100,300,float('inf')]:
        for sign in [-1,1]:
            for reverse in [False,True]:
                support=[(-b,-a) for a,b in anchors[::-1]] if reverse else anchors
                for phase in np.linspace(-40,140,601):
                    js=joints([pose(phase+12*i,b,radius,sign,True) for i,b in enumerate(support)])
                    for j in js:
                        assert j['minimum_side_gap']>.15,(radius,phase,j)
                        assert abs(j['shear'])<.14,(radius,phase,j)
                        if radius>=68:assert abs(j['shear'])<.10,(radius,phase,j)
                        report['maximum_transition_shear_m']=max(report['maximum_transition_shear_m'],abs(j['shear']))
                        report['minimum_connection_side_gap_m']=min(report['minimum_connection_side_gap_m'],j['minimum_side_gap'])
                        report['transition_samples']+=1
    report['R68_transition_max_shear_m']=max(abs(j['shear']) for phase in np.linspace(-40,140,601)
        for j in joints([pose(phase+12*i,b,68,1,True) for i,b in enumerate(anchors)]))
    old_transition=max(abs(j['shear']) for phase in np.linspace(-40,140,601)
        for j in joints([pose(phase+12*i,b,68,1,True) for i,b in enumerate(OLD)]))
    assert report['R68_transition_max_shear_m']<old_transition/5
    report['old_R68_transition_max_shear_m']=old_transition
    (ROOT/'preview/v8_curves.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    return report

def plot(report):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon
    from matplotlib.font_manager import FontProperties
    font=FontProperties(fname='C:/Windows/Fonts/msyh.ttc')
    anchors=[(-3.8,4.75),(-4.85,4.85),(-4.75,3.8)]
    fig,axes=plt.subplots(2,1,figsize=(14,6),layout='constrained')
    for ax,bs,title,values in zip(axes,[OLD,anchors],['Before: single off-centre tangent','After: two rail samples, four visible bogies'],[report['old_R68'],report['new_R68']]):
        ps=[pose(6+12*i,b,68) for i,b in enumerate(bs)]
        rail=np.array([track(s,68)[0] for s in np.linspace(-3,39,400)])
        ax.plot(rail[:,1],rail[:,0],ls='--',lw=1,color='#647c85')
        for p,v in ps:
            n=np.array([v[1],-v[0]])
            points=np.array([p+z*v+x*n for z,x in [(-5.75,-1.345),(-5.75,1.345),(5.75,1.345),(5.75,-1.345)]])
            ax.add_patch(Polygon(points[:,::-1],facecolor='#d4dde2',edgecolor='#274b66',lw=1.5))
        for ((p,v),(q,w)),metric in zip(zip(ps,ps[1:]),values):
            n=np.array([v[1],-v[0]]);m=np.array([w[1],-w[0]])
            points=np.array([p+5.735*v-1.2915*n,p+5.735*v+1.2915*n,q-5.735*w+1.2915*m,q-5.735*w-1.2915*m])
            ax.add_patch(Polygon(points[:,::-1],color='#c04e49' if abs(metric['shear'])>.15 else '#439da2'))
        for u in [2.2,13.15,22.85,33.8]:
            point,_=track(u,68);ax.plot(point[1],point[0],'o',color='#152e41',ms=5)
        ax.set_title(title+' | R = 68 m | lateral mismatch %.4f m'%max(abs(j['shear']) for j in values),loc='left',fontsize=12)
        ax.set_aspect('equal');ax.set_xlim(-2,40);ax.set_ylim(-2.5,12);ax.grid(alpha=.15)
        ax.set_ylabel('Lateral (m)');ax.set_xlabel('Along view (m)')
    fig.suptitle('连接处对照：定位点决定车体姿态，未增加可见轮组',fontproperties=font,fontsize=15)
    fig.savefig(ROOT/'preview/v8_curve_r68.png',dpi=150)
    plt.close(fig)

if __name__=='__main__':
    result=check();plot(result);print(json.dumps(result,indent=2))
