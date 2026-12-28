// Path motion in design coordinates. Feet are keyed to fixed world contacts.
#pragma once
#include <cmath>
#include <algorithm>
namespace motion {
constexpr double pi=3.141592653589793;
inline double unit(double v){return std::clamp(v,0.,1.);}
inline double smooth(double v){v=unit(v);return v*v*(3-2*v);}
struct Foot {double offset=0, lift=0;};
struct Pose {
    double progress=0, height=0, squash=0, stride=0, turn=0;
    Foot feet[2];
};
inline Pose walk(double time,double distance,double scale){
    Pose p;
    if(distance<.001){p.progress=1;return p;}
    int steps=std::max(2,1+int(std::ceil(distance/(35*scale))));
    double clock=unit(time)*steps;
    int i=std::min(steps-1,int(clock));
    double u=clock-i,step=distance/(steps-1);
    // Half steps at each end leave both feet together when stopping.
    double a=std::max(0.,i-.5),b=std::min(steps-1.,i+.5);
    double root=(a+(b-a)*(u-.06*std::sin(2*pi*u)))*step;
    p.progress=root/distance;
    p.turn=smooth(clock)*smooth(steps-clock);
    double wave=std::sin(pi*u);
    int moving=i%2;
    p.feet[1-moving].offset=i*step-root;
    double from=std::max(0,i-1)*step,to=std::min(steps-1,i+1)*step;
    p.feet[moving]={(from+(to-from)*smooth(u))-root,13*scale*wave*wave};
    p.height=4*scale*wave*wave;
    p.stride=(p.feet[0].offset-p.feet[1].offset)/(35*scale);
    return p;
}
inline Pose hop(double time,double distance,double scale){
    Pose p;
    int count=std::max(1,int(std::round(distance/(122*scale))));
    double clock=unit(time)*count;
    int i=std::min(count-1,int(clock));
    double u=clock-i,air=unit((u-.15)/.7);
    p.progress=(i+air)/count;
    p.height=scale*std::min(70.,32+distance/(count*scale)*.26)*4*air*(1-air);
    p.squash=std::sin(pi*unit(u/.18))+.75*std::sin(pi*unit((u-.85)/.15));
    p.turn=smooth(clock*3)*smooth((count-clock)*3);
    p.stride=std::sin(2*pi*air);
    return p;
}
struct Flight {double x,y,fold;};
inline Flight land(double x,double y,double tx,double ty,double time){
    double u=unit(time),v=1-(1-u)*(1-u);
    return {x+(tx-x)*v,y+(ty-y)*smooth(u)-96*std::sin(pi*u)*(1-u),
            smooth((u-.77)/.23)};
}
}
