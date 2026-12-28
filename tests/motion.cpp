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
}
