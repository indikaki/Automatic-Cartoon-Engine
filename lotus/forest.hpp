// Lotus drawing primitives and bird() are imported directly from lake.cpp.
D eased(D x){x=clamp(x,0.,1.);return x*x*(3-2*x);}
void stroke(int k,D width){col(k);cairo_set_line_width(c,width);cairo_stroke(c);}
void blade(D x,D y,D a,D s,int hi,int lo){
 push(x,y,a,s); grad(-91,95,hi,lo);M(0,0);B(-29,-40,-13,-78,0,-92);B(21,-55,26,-22,0,0);cairo_fill(c);
 M(0,0);L(-2,-62);L(3,-26);col(0xfffac6,.24);cairo_fill(c);pop();
}
#include "habitat.hpp"
#include "acting.hpp"
void forest_tree(D x,D y,D s,D t){
 push(x,y,0,s);
 grad(-320,310,0x233459,0x59344a);M(-64,0);B(-5,-46,-46,-264,-58,-384);L(12,-384);B(-9,-180,17,-13,86,0);cairo_fill(c);
 for(int i=0;i<4;i++){M(-28+11*i,-255);B(-24+i*8,-137,-15+i*8,-40,12*i,-18);stroke(0x744151,3);}
 for(int j=0;j<16;j++){D a=j*2.4;push(85*cos(a),-350+57*sin(a),.04*sin(t+j));grad(-75,134,0x78c54e,0x095355);oval(0,0,78,69);pop();}
 pop();
}
extern "C" void cairo_user_to_device(P,D*,D*),cairo_device_to_user(P,D*,D*);
bool moonlit=false;
D noseX=0,noseY=0;
void forest_background(D t,int mode){
 bool dusk=mode==3;
 if(moonlit){grad(0,410,0x181345,0x4772ae);cairo_paint(c);P g=cairo_pattern_create_radial(437,112,39,437,112,171);stop(g,0,0xa5fcff,.72);stop(g,1,0x609fff,0);use(g);oval(437,112,172,172);oval(437,112,52,52,0xfff7cb);oval(415,103,9,8,0xeee6cb);oval(443,141,13,7,0xeee6cb);}else{
 P sky=cairo_pattern_create_linear(0,0,0,413);
 stop(sky,0,dusk?0x6751b0:0x38aed8);stop(sky,.57,dusk?0xff887b:0xb8f3e1);stop(sky,1,0xffe798);use(sky);cairo_paint(c);
 D sy=dusk?150+4*t:141-1.6*t;
 P glow=cairo_pattern_create_radial(731,sy,46,731,sy,264);stop(glow,0,0xffe36b,.95);stop(glow,1,0xffe790,0);use(glow);oval(731,sy,265,265);
 grad(sy-64,128,0xfffee5,0xffdb6b);oval(731,sy,64,64);
 for(int j=0;j<8;j++){push(fmod(j*247+t*(7+j),1600.)-160,70+j%4*37);col(0xfff4d6,.48);oval(0,0,105,8);oval(-24,-9,31,12);oval(14,-8,46,20);pop();}
 }
 srand(421);
 for(int j=0;j<3;j++){
  int day[]={0x81bfad,0x439e92,0x176773},eve[]={0xc47089,0x754880,0x353761};
  grad(206+49*j,145,dusk?eve[j]:day[j],moonlit?0x4d7395:dusk?0xffb76d:0x90d98a);
  M(0,455);for(int x=0;x<=1280;x+=5)L(x,235+55*j+55*sin(.009*x+1.8*j)+12*cos(.019*x));L(1280,455);cairo_fill(c);
 }
 for(int j=0;j<115;j++){D x=rnd()*1280;grad(312,110,dusk?0x663e70:0x47994b,dusk?0x272d52:0x0e5259);oval(x,410,22+rnd()*29,19+rnd()*61);}
 if(!moonlit)flock(t);
 if(mode<2){
  push(mode?805:938,419,0,mode?1.22:.89);
  for(int j=-3;j<=3;j++){grad(-262,264,0x79958c,0x273657);oval(j*49,-79,61,187-11*abs(j),-1,j*.065);oval(j*49,-248+10*abs(j),51,19,0x599341);}
  grad(-252,260,0xfffeda,0x47ceeb);M(-60,-250);B(-69,-182,-53,-67,-101,4);L(109,4);B(64,-87,61,-208,53,-250);cairo_fill(c);
  for(int j=0;j<46;j++){D h=fmod(t*260+j*53,218.);col(0xffffff,.58);oval((j%17-8)*(6+.011*h),-230+h,1+j%3,16+j%8);}
  for(int j=0;j<35;j++){col(0xdaffff,.78);oval(-110+j*6.5,-10-9*sin(t*6+j),18,8+rnd()*13);}pop();
 }
 if(dusk){palm(205,414,1.42,.23,t);palm(1100,410,1.62,-.26,t);}
 grad(418,100,moonlit?0x3895ad:dusk?0xe08590:0x3ec8d1,dusk?0x613e7d:0x166577);cairo_rectangle(c,0,418,1280,112);cairo_fill(c);
 for(int j=0;j<235;j++){D x=rnd()*1280,y=rnd()*96;col(abs(x-(moonlit?437:731))<54+y?0xffed97:0xecffff,.34+.3*sin(4*t+j));oval(x+14*sin(t*2+j),421+y,4+29*rnd(),1.5);}
 shoreline(t,mode);
 if(mode!=2){lotus(269,468,.48,t);lotus(1010,480,.57,t);}
 grad(490,238,dusk?0xf7b057:0xbade59,0x116352);M(0,424);B(342,545,914,505,1280,429);L(1280,720);L(0,720);cairo_fill(c);
 grad(508,217,dusk?0xffcd77:0xffdf91,0xc77b51);oval(645,656,534,132);
 for(int i=0;i<96;i++){D x=rnd()*1190,y=556+rnd()*164;col(0xfff9b3,.32);oval(x,y,2+10*rnd(),2);}
 if(mode==2){
  grad(508,178,0x653049,0xae6741);oval(849,609,199,86);
  for(int j=0;j<19;j++)oval(699+j*16,610+44*sin(j*43)+4*cos(t*3+j),20,2,0xd48451);
 }
 for(int j:{-1,1}){
  forest_tree(640+j*588,520,1.62,t);forest_tree(640+j*480,470,1.04,t);
  for(int k=0;k<45;k++){D x=640+j*(323+310*rnd());grad(-30,150,0x0b454f,0x187755);oval(x,14-68*cos(x*.008),60,54);}
  for(int k=0;k<44;k++){D x=640+j*(450+204*rnd());blade(x,510+80*rnd(),1.33*sin(k)+.12*sin(t+k),.4+rnd(),k%3?0x8fdb43:0x1eac75,0x065456);}
 }
 bank(t);sunlight(t,dusk);canopy(t);
}
void foreground(D t){
 srand(78);
 for(int i=0;i<143;i++){
  D x=rnd()*1300,s=.18+pow(abs(x-640)/640.,6)*1.8;
  blade(x,738,sin(i)+.12*sin(2*t+x/91),s*(.5+rnd()),i%2?0x38aa66:0x147668,0x082e45);
  if(i%6==0&&s>.45){push(x,710-s*48,.13*sin(t+i),.78);for(int j=0;j<5;j++)oval(13*cos(j*tau/5),13*sin(j*tau/5),13,8,i%4?0xff8073:0xffea98,j*tau/5);oval(0,0,7,7,0xffb42a);pop();}
 }
 for(int i=0;i<32;i++){D x=rnd()*1280+20*sin(t+i),y=175+rnd()*420+13*sin(2*t+i);col(0xfffb8e,.4+.39*sin(3*t+i));oval(x,y,2,2);}
}
D phase,travel,face,clockTime;
D propReach=0,propHeight=0,pawX=0,pawY=0;
bool playing=false,holdReel=false;
bool rescue;
D pullTime(){return eased((phase-.54)/.33);}
D loadShift(){return -53*pullTime()+7*sin(phase*65)*sin(pullTime()*3.14159);}
void fruit(D x,D y,int n){
 push(x,y);blade(0,-10,.92,.16,0xacde40,0x12793e);grad(-13,28,0xffc552,n%2?0xdf2145:0xff691c);oval(0,0,14,14);oval(-5,-6,4,2,0xffedbf,-1);pop();
}
motion::Pose pose;
D sideways,vertical,attention,pathLength;
motion::Heading heading;
int setting;
void set_motion(int kind,int action,D elapsed,D duration,D dx,D dy,D scale,D facing){
 D time=motion::unit(elapsed/duration),distance=hypot(dx,dy);
 pathLength=distance;
 heading=motion::heading(elapsed,duration,dx,dy,facing);
 pose={};face=facing;
 attention=eased((elapsed-duration-.24)/.32);
 if(kind==3||kind==6)pose.progress=time;
 else{
  time=heading.time;
  face=heading.sign;
  if(action==1)pose=motion::hop(time,distance,scale);
  else if((kind==2||kind==4)&&distance>.001)pose=motion::quadruped(time,distance,scale);
  else pose=motion::walk(time,distance,scale);
  pose.turn=heading.moving;
 }
 travel=pose.progress;
 if(kind==6&&dx!=0)face=dx<0?-1:1;
 sideways=distance?dx/face/distance:0;
 vertical=distance?dy/distance:0;
}
void forest_bird(D x,D y,D tx,D ty,D s,D t,D age,D duration,D mouth){
 auto p=motion::land(x,y,tx,ty,age/duration);
 D dir=tx<x?-1:1;
 if((tx-x)*(tx-640)>0){
  D bank=tx+(tx>x?99:-99);
  D u=age/duration;
  if(u<.67){
   p=motion::land(x,y,bank,ty-62,u/.67);
   p.fold=0;
  }else{
   p=motion::land(bank,ty-62,tx,ty,(u-.67)/.33);
   dir=-dir;
  }
 }
 if(rescue&&phase>.34&&phase<.71){
  D u=eased((phase-.34)/.14),v=eased((phase-.54)/.035),back=eased((phase-.575)/.135);
  D dip=u-back;
  p.x=tx+(683+71*v-tx)*dip;
  p.y=ty+(545-ty)*dip-54*sin(dip*3.141593);
  p.fold=1-eased(dip*4);
  if(phase>.442&&phase<.666)dir=1;
 }else if(p.fold>=1)dir=tx>640?-1:1;
 push(p.x,p.y,0,s);cairo_scale(c,dir,1);
 if(p.fold>.02)for(int j:{-1,1}){
  D x0=j*12,foot=25+14*p.fold;
  M(x0,16);L(x0-3,foot);L(x0+7,foot);stroke(0xc96527,4);
  for(int k=0;k<3;k++){D a=x0+5*k-4;M(a,foot);B(a+2,foot-1,a+5,foot,a+5,foot+5);stroke(0xffb52a,2.6);}
 }
 voiceLevel=mouth;wingFold=p.fold;
 bird(0,0,1,t,false);
 wingFold=voiceLevel=0;pop();
}
void limb(D x,D y,D kneeX,D kneeY,D fx,D fy,D width,int fur,int shade){
 M(x,y);L(kneeX,kneeY);stroke(shade,width+3);
 M(kneeX,kneeY);L(fx,fy);stroke(shade,width+1);
 oval(kneeX,kneeY,width*.53,width*.53,shade);
 grad(y,fy-y,fur,shade);
 M(x,y);B(kneeX,kneeY-5,kneeX,kneeY+5,fx,fy);
 cairo_set_line_width(c,width);cairo_stroke(c);
}
void forest_animal(int kind,D x,D y,D s,D t,D mouth,int action=0){
 bool hare=kind==1,lion=kind==2,fawn=kind==4;
 D haul=pullTime();
 if(kind==3){push(x,y);cairo_scale(c,face,1);voiceLevel=mouth;bird(0,0,s,t,false);voiceLevel=0;pop();return;}
 bool pulling=action==2&&phase>.35&&phase<.94&&pose.turn==0;
 bool eat=action==3&&!playing&&phase<.3;
 D clap=action==3&&!eat?.5+.5*cos(13*t+.32*kind):0;
 D w=sin(10*t),gait=pose.stride;
 if(rescue&&(lion||kind==0))x+=loadShift();
 if(rescue&&fawn){x=844-278*haul;y=687-60*haul-55*sin(3.14159*haul);face=-1;gait=sin(t*14)*(1-haul);}
 D hop=pose.height,turn=pose.turn,compression=1-.13*pose.squash;
 shadow(x,y,s,hop,setting==3);
 push(x,y-hop,0,s);cairo_scale(c,face*(1+.08*pose.squash),compression);
 int k=lion?0xffb22e:hare?0xfff8eb:fawn?0xe98a42:0xb75c33;
 int shade=lion?0xd96215:hare?0xc597af:fawn?0x93432c:0x642835;
 int cream=hare?0xffffff:0xffe6b6;
 D lean=pulling?-.12*sin(phase*65):.028*sin(t*3+kind)+.095*turn+.035*gait;
 D look=turn*7+2*sin(t*1.45+kind)+mouth*1.6;
 D tilt=0;
 if(setting==1 && kind==0){
  D honey=1-eased((t-2.25)/.55);
  look+=face*(5-12*honey)*attention;
  tilt=(-.13+.27*honey)*face*attention;
 }else if(hare&&!rescue){
  look+=3*attention;
  tilt=-.08*attention;
 }
 if(rescue&&fawn)look=3;
 if(rescue&&hare)look=4;
 // Ease in and out of the speaker focus while keeping feet on the path.
 D strength=min(1.,acting.weight)*(1-turn);
 D tx=acting.weight>0?acting.targetX/acting.weight:x;
 D ty=acting.weight>0?acting.targetY/acting.weight:y-160*s;
 D yaw=clamp(look/11.,-1.,1.);
 D pitch=0;
 if(rescue){
  yaw=fawn||hare?.78:.85;
  pitch=fawn?-.2:.22;
 }
 if(setting==3&&!rescue)yaw=face*tanh((640-x)/170.)*.65;
 if(setting==0&&hare) {yaw=face*.8; pitch=-.75;}
 if(turn>0)yaw=yaw*(1-turn)+heading.side;
 D focusX=face*tanh((tx-x)/145.),focusY=tanh((ty-y+160*s)/170.);
 yaw+=(focusX-yaw)*strength;
 pitch+=(focusY-pitch)*strength;
 D fear=rescue&&fawn?1-eased((haul-.65)/.31):0;
 D worry=max(fear,min(1.,acting.alarm)*(rescue?.35:.88));
 D joy=(1-worry)*max(acting.joy,setting==3?.48+.48*pow(max(0.,sin(4*t+kind)),4):0.);
 D gesture=acting.speaking*(.65+.35*sin(5*t+kind));
 D breath=sin(3.1*t+kind*1.8)*1.6;
 look=yaw*(fawn?8:11);
 tilt+=pitch*.13+yaw*.04+gesture*.052;
 lean+=.025*gesture+.019*sin(t*1.6+kind);
 // Separate near and far contact lanes. Project the spine along the path.
 D quad=lion?heading.moving:0;
 D profile=heading.side;
 D rear=heading.back;
 D spine=fawn?1-.77*heading.moving*(1-abs(sideways)):profile;
 D q=lion?quad:(fawn?1:0);
 D reach=lion?45:36;
 D depth=heading.moving*vertical;
 if(lion){
  D ty=-75+18*sin(t*4);
  M(-26-16*profile,-48);B(-106,15,-75,ty-21,-108,ty);
  stroke(k,9);oval(-108,ty,12,21,0xae3925,-.7);
 }
 if(hare&&rear<.5)oval(-45,-51,20,18,0xffffff);
 auto leg=[&](int i){
  bool front=i>=2,near=i%2;
  D lane=near?1:-1;
  auto step=motion::paw(heading.time,pathLength,s,i,travel*pathLength);
  D hip=(front?1:-1)*reach*spine+lane*(7+13*abs(depth));
  D ground=(front?1:-1)*depth*23+(near?0:-7);
  D fx=hip+step.offset*sideways/s;
  D fy=ground+(hop+step.offset*vertical-step.lift)/s-(lion?9:6);
  D start=-79+(front?1:-1)*depth*15;
  if(fawn&&rescue){fx+=gait*(near?9:-9);fy-=abs(gait)*6;}
  if(lion){
   D home=front?lane*47:lane*26;
   hip=home+(hip-home)*quad;
   fx=home+(fx-home)*quad;
   fy=front?-46+(fy+46)*quad:fy;
   start=(front?-92:-52)*(1-quad)+start*quad;
  }
  D knee=hip+(front?7:-8)+.32*(fx-hip);
  D width=lion?24:12;
  int fur=near?k:shade;
  limb(hip,start,knee,(start+fy)*.5,fx,fy,width,fur,shade);
  if(lion){
   grad(fy-12,22,near?0xffce58:0xc45a1c,shade);oval(fx+4,fy,18,10);
   for(int n=0;n<3;n++)oval(fx+5+n*5,fy+3,1.5,3,cream);
  }else oval(fx+2,fy,10,7,0x422338);
 };
 if(fawn||quad>0){
  leg(0);leg(2);
  if(fawn)oval(-57*spine,-93,27,12,cream,.68+.26*sin(t*5));
  grad(-125,83,k,shade);
  oval(0,-83,44+(lion?27:16)*spine,36+8*quad);
  if(rear<.5)oval(8*spine,-64,33+13*spine,14,cream);
  leg(1);leg(3);
  if(lion){
   grad(-111,80,k,shade);oval(45*spine+7,-78+depth*15,18,27);
  }
  grad(-118,68,k,shade);oval(-reach*spine+7,-80,lion?28:19,lion?33:24);
  if(fawn){
   oval(32*spine,-111,25,49,k,.32*spine);
   oval(46*spine,-107,13,42,cream,.28*spine);
   for(int j=0;j<8;j++)oval((-44+j*8)*spine,-98+7*sin(j*2),3.5,3,cream);
  }
 }
 if(!fawn&&!quad){
  for(int j:{-1,1}){
   auto step=pose.feet[j>0];
   D hip=j*(26-20*profile);
   D fx=hip+step.offset*sideways/s,fy=-9+(hop+step.offset*vertical-step.lift)/s;
   if(action==1){
    fx=hip-19*gait;
    fy=-9-13*min(1.,hop/(20*s));
   }
   fy-=j<0?7*profile:0;
   int fur=j<0&&profile>.55?shade:k;
   limb(hip,-52,hip+7+profile*8+.45*(fx-hip),-29,fx,fy,29,fur,shade);
   push(fx,fy,action==1?.31*gait:0);
   grad(-12,24,fur,shade);oval(6,0,hare?30:23,12);
   for(int n=0;n<3;n++)oval(5+n*6,4,2,4,cream);
   pop();
  }
  // Swing the far arm behind the chest.
  if(profile>.01){
   D px=16+28*gait;
   limb(13,-94,px*.6,-68,px,-48,23,shade,shade);
   oval(px,-48,14,15,shade);
  }
 }
 if(!fawn&&quad<.95){
  push(0,-42+breath,lean);cairo_scale(c,1-.14*profile,1-.62*quad);grad(-105,130,k,shade);
  D b=hare?43:lion?51:64;M(-34,-93);B(-b,-70,-b-24,23,0,23);B(b+24,23,b,-70,34,-93);cairo_fill(c);
  if(rear<.5){grad(-67,79,0xfff6d6,cream);oval(2+profile*25,-21,b*.64-profile*13,39);}
  pop();
  if(hare&&rear>.5){grad(-107,84,0x24c7ab,0x096273);oval(0,-64,39,38);}
  else if(hare){push(15*profile,0);cairo_scale(c,1-.3*profile,1);rabbitVest(turn);pop();}
  if(kind==0)scarf(lean,t);
 }
 if(rear>.5&&hare)oval(0,-47,21,20,0xffffff);
 D hx=fawn?43*spine:lean*58+profile*(lion?53:15),hy=(fawn?-164:hare?-150:-166)+3*sin(t*3+kind)+mouth*2;
 push(hx+4*yaw,hy+49*quad+depth*17*q+breath+3*gesture+fear*2*sin(21*t),lean+tilt+.04*sin(t*2+kind));
 cairo_scale(c,1-.059*abs(yaw),1+.02*gesture);
 if(lion){
  for(int j=0;j<17;j++){push(0,0,tau*j/17+.026*sin(4*t+j));grad(-90,80,0xff7530,0x902034);M(-27,-32);B(-41,-69,-8,-72,9,-92);B(5,-72,33,-50,24,-27);cairo_fill(c);pop();}
  grad(-75,151,0xdb4921,0x862030);oval(0,1,73,74);
 }
 for(int j:{-1,1}){
  push(j*(hare?24:44)*(1-.48*profile)-15*profile,-37+j*profile*5,j*(hare?.27:fawn?.98:.51)+.13*sin(4*t+j)+.28*gait);
  D h=hare?59:fawn?32:23;
  cairo_rotate(c,j*(fear*.49-.11*gesture));
  grad(-2*h,2*h,k,shade);oval(0,9-h,21,h+4);if(rear<.5)oval(0,8-h,12,h*.77,hare?0xff94aa:0xe58063);pop();
 }
 // Rounded cheeks and a tapered forehead give each silhouette a distinct profile.
 D width=fawn?48:hare?55:lion?57:61;
 push(0,0);cairo_scale(c,width/60.,1.);
 P fur=cairo_pattern_create_radial(-22,-37,5,4,0,67);
 stop(fur,0,hare?0xffffff:lion?0xffdb64:fawn?0xffbc65:0xe28a48);
 stop(fur,.63,k);stop(fur,1,shade);use(fur);
 M(0,-58);B(33,-58,50,-39,55,-12);B(62,2,69,24,49,38);
 B(30,56,14,56,0,56);B(-14,56,-30,56,-49,38);
 B(-69,24,-62,2,-55,-12);B(-50,-39,-33,-58,0,-58);cairo_fill(c);
 M(-54,-10);B(-51,-41,-27,-59,4,-57);B(-29,-54,-45,-36,-54,-10);col(0xffefaf,.58);cairo_fill(c);
 pop();
 if(rear<.55){
 push(look*(1-profile)+profile*(fawn?27:34),pitch*4);
 cairo_scale(c,1-.22*profile,1);
 if(fawn)for(int i=-1;i<=1;i++)oval(i*10,-39+abs(i)*4,3,6,cream);
 if(lion||hare||kind==0){
  push(-5,-50,.04*sin(t*4+kind));
  grad(-18,30,hare?0xffffff:lion?0xffd251:0xc77135,k);
  M(-19,3);B(-25,-6,-20,-13,-31,-18);B(-19,-18,-8,-11,-6,-7);
  L(-10,-21);B(7,-15,14,-8,16,4);B(5,11,-9,11,-19,3);cairo_fill(c);pop();
 }
 for(int j:{-1,1}){
  if(j>0&&profile>.79)continue;
  push(j<0?profile*6:-profile*4,0);
  if(j>0)cairo_scale(c,max(.08,1-profile*1.15),1);
  col(hare?0xfa82a2:0xff865c,.63);oval(j*31,15,10,5);
  cartoonEye(j,kind,yaw,pitch,t,worry,joy,gesture);pop();
 }
 push(profile*12,0);
 if(moonlit&&kind==0){noseX=4*yaw;noseY=14;cairo_user_to_device(c,&noseX,&noseY);}
 muzzle(hare,lion,fawn,cream,max(mouth,fear*(.5+.21*w)),worry,joy,yaw);
 if(hare)for(int j:{-1,1})for(int n=0;n<3;n++){
  M(22*j,23+n*3);L(53*j,18+8*n);stroke(0xba8791,1.25);
 }
 pop();pop();
 }
 pop();
 if(!fawn&&quad==0){
  for(int j:{-1,1}){
   if(j>0&&profile>.68&&!holdReel)continue;
   D px=j*(58-11*turn)+17*gait*j,py=-42+5*sin(t*4+j)-9*turn;
   if(action!=3&&!pulling&&j*yaw>0){
    D wave=gesture*(1-turn);
    px+=j*19*wave;py-=54*wave;
   }
   if(setting==1&&kind==0&&j*face==-1){
    D reach=eased((t-1.5)/.4)*(1-eased((t-2.4)/.55));
    px+=j*23*reach;py-=76*reach;
   }
   if(action==3&&turn==0){px=j*(39-clap*25);py=eat?-89-28*sin(t*6):-73+4*w;}
   if(action==2&&turn==0){
    D grip=eased((phase-.31)/.04)*(1-eased((phase-.94)/.045));
    px+=(48+j*25-px)*grip;py+=(-77-py)*grip;
   }
   if(rescue&&hare&&j==1){
    D guide=eased((phase-.08)/.07)*(1-eased((phase-.84)/.1));
    px+=(85-px)*guide;py+=(-95+9*w-py)*guide;
   }
   if(propReach>0 && j==1 && turn==0 && action!=3){
    px+=(77-px)*propReach;
    py+=((propHeight-y)/s-py)*propReach;
   }
   D shoulder=j*(40-profile*24);
   if(j>0){px+=(16+28*gait-px)*profile;}
   if(j<0){
    px+=( -12-31*gait-px)*profile;
    py+=(-45+7*abs(gait)-py)*profile;
   }
   // Follow the visible arm, including the hop and squash transforms.
   if(holdReel && j==1){
    px=77+4*pose.stride;
    py=(522-y)/s+5*pose.stride;
   }
   if(j==(!holdReel&&profile>.68?-1:1)){
    pawX=x+face*s*(1+.08*pose.squash)*px;
    pawY=y-hop+s*compression*py;
   }
   limb(shoulder,-94,(shoulder+px)/2+j*6,(py-94)/2+6,px,py,26,k,shade);
   oval(shoulder,-94,13,12,k);
   
   grad(py-15,32,k,shade);oval(px,py,17,17);if(profile<.55&&rear<.5)oval(px,py+3,8,6,cream);
   for(int toe=-1;toe<=1;toe++)oval(px+toe*6,py-6+abs(toe)*2,2.3,3,cream);
   if(eat&&j==1)fruit(px,py-14,kind);
  }
 }
 pop();
 if(fawn&&rescue&&haul<.5){
  D opacity=1-eased(haul*2);
  col(0x985036,opacity);oval(x,650,82,41);
  for(int i=0;i<4;i++)ring(x,620,51+fmod(t*42+i*13,50.),opacity*.28);
  for(int i=0;i<13;i++){
   D q=fmod(t*1.55+i*.33,1.);
   col(0xb36941,(1-q)*opacity);
   oval(x+(i%2?1:-1)*(38+59*q),625-(90+i*7)*q*(1-q),3,6);
  }
 }
}
void forest_props(int mode,D t,D u){
 phase=u;
 if(mode==0)for(int j=0;j<7;j++){
  D x=130+j*161+91*sin(t*1.5+j),y=320+63*sin(t*2+j);push(x,y,.34*sin(t+j));
  for(int k:{-1,1}){D b=abs(sin(t*16+j));oval(k*11*b,0,2+10*b,15,j%2?0xff8c2b:0xed4893,k*.47);oval(k*12*b,-6,1+3*b,4,0xffeb82);}oval(0,0,2,9,0x503831);pop();
 }
 if(mode==1){
  M(24,189);B(142,130,291,294,392,262);stroke(0x503044,19);
  for(int i=0;i<12;i++)blade(294+i*7,266,-.82+i*.17,.7,0x92db45,0x137465);
  push(344,266,.05*sin(t*3));for(int j=0;j<6;j++){grad(j*14,26,0xffdf55,0xce5c1d);oval(0,17+j*14,43-4*abs(j-3),15);}oval(0,62,12,9,0x582135);pop();
  for(int j=0;j<4;j++){push(344+92*cos(t*4+j),323+53*sin(t*5+j));oval(0,-7,6,4,0xffffff);oval(0,0,9,6,0xffb319);oval(1,0,3,6,0x271a28);pop();}
 }
 if(mode==3&&!playing){oval(640,679,130,21,0x973845);for(int j=0;j<12;j++)fruit(542+j*18,666+7*sin(j),j);}
}
void vine(){
 if(!rescue||phase<.35||phase>.94)return;
 D a=eased((phase-.36)/.12),p=pullTime(),h=sin(tau*.5*a);
 D x=480+a*320-71*(1-eased((phase-.54)/.035))*a-278*p,y=555-128*h-58*p-55*sin(3.14159*p);
 for(int j=0;j<2;j++){
  D v=559-j*2;M(286+loadShift(),v);L(475+loadShift(),v);B(512+loadShift(),v-145*h,x-42,y-90*h,x,y-j*2);stroke(j?0xdaf357:0x476628,j?3:10);
 }
 for(int j=0;j<5;j++)blade(307+j*37+loadShift(),558,1.93,.26,0x84cf39,0x377836);
}

// Additional worlds share the original Cairo palette, gradients and path primitives.
void adventure_world(D t,int mode){
 setting=mode;
 if(mode==7){
  grad(0,720,0x65b9df,0xffe4a5);cairo_paint(c);
  oval(1030,100,65,65,0xffefb0);
  for(int j=0;j<7;j++){D x=fmod(j*240+t*8,1600.)-140;col(0xffffff,.65);oval(x,100+j%3*55,90,24);}
  grad(300,240,0x42b5c8,0x176c91);cairo_rectangle(c,0,300,1280,240);cairo_fill(c);
  for(int j=0;j<18;j++){D y=320+j*11;col(0xc9f8ef,.45);oval(fmod(j*173+t*24,1450.)-80,y,45+j*2,2);}
  grad(485,235,0xffe3a4,0xc99759);M(0,505);B(300,440,650,560,1280,480);L(1280,720);L(0,720);cairo_fill(c);
  for(int j=0;j<55;j++){D x=fmod(j*137.,1280.),y=550+fmod(j*37.,165.);oval(x,y,3,1,0xb78a55);}
 }else if(mode==8){
  grad(0,720,0x151b49,0xc48caa);cairo_paint(c);
  oval(1010,108,70,70,0xffe3ad);
  for(int j=0;j<45;j++){D x=fmod(j*197.,1280.),y=fmod(j*73.,300.);col(0xfff4cb,.5+.4*sin(t*2+j));oval(x,y,2,2);}
  for(int j=0;j<5;j++){D x=250+j*160,h=160+55*(j%2);grad(250,220,0xb9a9cb,0x635d91);cairo_rectangle(c,x,440-h,110,h);cairo_fill(c);M(x-15,440-h);L(x+55,350-h);L(x+125,440-h);fill(0x59436e);oval(x+55,470-h,13,24,0xffd88d);}
  grad(460,260,0x758e83,0x364f54);cairo_rectangle(c,0,460,1280,260);cairo_fill(c);
  for(int j=0;j<9;j++){D x=j*160;col(0xd5b5e4,.6);oval(x,560+20*sin(j),12,5);}
 }else{
  grad(0,720,0x080e29,0x34365f);cairo_paint(c);
  for(int j=0;j<100;j++){D x=fmod(j*197.,1280.),y=fmod(j*73.,460.);col(0xe4f2ff,.5+.4*sin(t*1.4+j));oval(x,y,1+j%3,1+j%3);}
  grad(70,210,0x8cc8dc,0x4a598f);oval(960,170,120,120);
  grad(470,250,0x9e9ab1,0x48475d);M(0,510);B(320,440,870,550,1280,470);L(1280,720);L(0,720);cairo_fill(c);
  for(int j=0;j<12;j++){D x=j*119,y=560+fmod(j*41.,130.);oval(x,y,38,9,0x66647c);oval(x,y-3,29,5,0x858197);}
 }
}

void world_background(D t,int mode){
 if(mode>=7){adventure_world(t,mode);return;}
 setting=mode;
 if(mode<4){forest_background(t,mode);return;}
 grad(0,720,0x8bcbe8,0xffe9ba);cairo_paint(c);
 oval(1050,95,55,55,0xffefb0);
 grad(410,310,0x8eae72,0x496c45);cairo_rectangle(c,0,410,1280,310);cairo_fill(c);
 if(mode==4||mode==5){
 for(int j=0;j<7;j++){D x=j*205-35,y=390-35*(j%3);push(x,y);grad(-190,190,0xf4d5aa,0xb28c70);cairo_rectangle(c,0,-180,160,180);cairo_fill(c);M(-15,-180);L(80,-250);L(175,-180);fill(0x914b43);for(int k=0;k<2;k++){cairo_rectangle(c,20+k*80,-140,40,55);fill(0x527c91);}cairo_rectangle(c,65,-70,35,70);fill(0x75543f);pop();}
 grad(490,230,0x777c80,0x454b50);cairo_rectangle(c,0,490,1280,230);cairo_fill(c);for(int j=0;j<12;j++){cairo_rectangle(c,j*120,600,65,5);fill(0xf5e6bc);}
 }else{for(int j=0;j<10;j++)forest_tree(j*150,490,.7,t);grad(470,250,0x9bc76c,0x4e7c3c);cairo_rectangle(c,0,490,1280,230);cairo_fill(c);}
}
void world_actor(int kind,D x,D y,D s,D t,D mouth,int action){
 if(kind<5){forest_animal(kind,x,y,s,t,mouth,action);return;}
 col(0x263e30,.25);oval(x,y+4,75*s,12*s);
 push(x,y-pose.height,0,s);cairo_scale(c,face,1);
 if(kind==5){
  D turn=abs(sideways)*pose.turn, speak=min(1.,acting.speaking);
  D down=acting.weight?clamp((acting.targetY/acting.weight-y+189*s)/(175*s),-.65,1.)*min(1.,acting.weight):0;
  D breath=1.6*sin(3*t)+speak*sin(9*t);
  for(int j:{-1,1}){
   auto step=pose.feet[j>0];D hip=j*18*(1-.65*turn);
   D fx=hip+sideways*step.offset/s,fy=-8+(pose.height+vertical*step.offset-step.lift)/s;
   limb(hip,-69,hip+7+.5*(fx-hip),-36,fx,fy,22,0x344575,0x222247);
   oval(fx+6,fy,20,10,0x782e43);oval(fx+6,fy-2,19,9,0xf45238);
   oval(fx+6,fy+5,20,4,0xffedd1);oval(fx+10,fy-7,6,2,0xffecce);
  }
  push(0,-68,.04*pose.stride);
  for(int j:{-1,1}){
   D wave=action==3?.5+.5*cos(t*13):0;
   D angle=j*(-.25+wave*.98)+(j==1?-speak*(.92+.3*sin(t*6)):0)+j*.65*pose.stride;
   push(j*31,-63+breath,angle);
   oval(0,32,10,27,0xbd613c);oval(2,31,9,25,0xf49c61);
   oval(0,12,14,21,0x08607d);oval(0,20,14,4,0xffbf37);
   oval(1,55,12,13,0xf9a466);oval(-8,49,5,8,0xffbd79);pop();
  }
  grad(-84,90,0x24d6c4,0x065382);M(-33,-75);B(-42,-50,-32,-25,-34,6);
  B(-14,13,21,13,35,5);L(34,-72);B(17,-87,-10,-89,-33,-75);cairo_fill(c);
  oval(6,-67,22,12,0xfd9235);oval(6,-70,15,12,0xab5339);
  oval(18,-39,10,10,0xffcd52);oval(20,-41,6,6,0xf96a35);
  push(4,-119+breath,.19*down+.03*sin(t*3)+.045*speak*sin(t*7));
  oval(-5,-8,52,53,0x301e31);
  grad(-53,102,0xffce89,0xd57044);oval(0,0,51,49);
  oval(-48,7,12,15,0xffb275);oval(-49,8,6,8,0xd86a51);
  grad(-66,60,0x674039,0x28182a);
  M(-47,6);B(-75,-49,-24,-81,18,-60);B(28,-60,34,-71,36,-76);
  B(41,-66,39,-61,35,-56);B(69,-59,62,-23,47,-21);
  B(42,-37,23,-38,14,-33);B(4,-22,-16,-16,-28,-14);L(-40,9);cairo_fill(c);
  M(-42,-32);B(-22,-64,5,-39,29,-54);B(4,-25,-22,-51,-42,-32);fill(0x75483d);
  push(9+turn*8,1);
  D blink=1-.97*max(0.,1-abs(fmod(t+.72,3.37)-1.68)/.095);
  for(int j:{-1,1}){
   D ex=j*(18-3*turn),ey=-3;
   oval(ex,16,10,5,0xed8056);
   push(ex,ey);cairo_scale(c,1,blink);
   oval(0,-1,12,16,0x50283a);oval(0,1,12,15,0xfff9eb);
   oval(3,1+4*down,8,11,0x813d23);oval(4,4*down,6,9,0x25172a);
   oval(2,-5+4*down,3,3,0xffffff);pop();
   oval(ex,-23-4*speak-3*acting.alarm,11,3,0x4c2632,j*(.1+.3*acting.alarm));
  }
  oval(5,11,5,3,0xc05b3e);
  D w=11+lipForm*2,h=3+mouth*11;
  M(3-w,22);B(0,25,8,24,3+w,21);B(10,23+h,-4,23+h,3-w,22);fill(0x592036);
  if(mouth>.36)oval(3,23+h*.53,5,1.7,0xff9187);
  pop();pop();pop();
 }else{
 grad(-100,100,0xe9a357,0x9c3e32);M(-105,-15);L(-105,-55);L(-55,-67);L(-25,-108);L(48,-108);L(78,-65);L(108,-50);L(108,-15);cairo_fill(c);
 M(-45,-67);L(-19,-98);L(15,-98);L(15,-67);fill(0xb9e2ed);M(23,-98);L(43,-98);L(65,-67);L(23,-67);fill(0x9fc8dc);
 for(int j:{-1,1}){push(j*65,-13,travel*tau*2);oval(0,0,25,25,0x30343a);oval(0,0,13,13,0xaeb9bc);oval(0,0,3,11,0x5a646c);pop();}
 }
 pop();
}
