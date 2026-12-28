#include "../lotus/motion.hpp"
#include <cassert>
using namespace motion;
bool near(double a,double b){return std::abs(a-b)<1e-6;}
int main(){
 for(double scale:{.6,1.,1.35})for(double d:{0.,16.,157.,665.}){
  auto prev=walk(0,d,scale);
  for(int i=1;i<=1200;i++){
   auto p=walk(i/1200.,d,scale);
   assert(p.progress>=prev.progress && p.progress<=1.000001);
   assert(std::min(p.feet[0].lift,p.feet[1].lift)<1e-6);
   for(int j:{0,1}){
    auto a=prev.feet[j],b=p.feet[j];
    if(a.lift<1e-12&&b.lift<1e-12)
     assert(near(prev.progress*d+a.offset,p.progress*d+b.offset));
   }
   prev=p;
  }
  assert(near(prev.progress,1)&&near(prev.height,0));
  for(auto f:prev.feet)assert(near(f.offset,0)&&near(f.lift,0));
  auto rest=hop(1.5,d,scale);
  assert(near(rest.height,0)&&near(rest.squash,0)&&near(rest.progress,1));
 }
 for(double u:{1.,1.3,5.,30.}){
  auto p=land(1360,295,720,220,u);
  assert(near(p.x,720)&&near(p.y,220)&&near(p.fold,1));
 }

 for(double dx:{-180.,180.}){
  auto start=heading(.12,2,dx,0,1);
  assert(start.time==0&&near(start.side,.5));
  auto moving=heading(1,2,dx,0,1);
  assert(near(moving.side,1)&&moving.sign*dx>0);
  assert(heading(2.6,2,dx,0,1).moving==0);
 }
 assert(heading(1,2,0,-140,1).back==1);
 assert(heading(1,2,0,140,1).back==0);
 for(double d:{25.,190.,437.})for(double s:{.75,1.,1.32}){
  double old[4]={},lift[4]={};
  for(int i=0;i<=1800;i++){
   double u=i/1800.;
   auto body=quadruped(u,d,s);
   int grounded=0;
   for(int leg=0;leg<4;leg++){
    auto f=paw(u,d,s,leg,body.progress*d);
    double x=body.progress*d+f.offset;
    if(f.lift<1e-10){
     grounded++;
     if(lift[leg]<1e-10)assert(near(x,old[leg]));
    }
    old[leg]=x;lift[leg]=f.lift;
    if(i==1800)assert(near(x,d)&&near(f.lift,0));
   }
   assert(grounded>=3);
  }
 }
}
