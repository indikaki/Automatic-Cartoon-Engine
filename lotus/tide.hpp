// All geometry is sampled from the continuous episode clock.
namespace tide {
void rect(D x,D y,D w,D h,int k=-1){
 cairo_rectangle(c,x,y,w,h);if(k>=0)col(k);cairo_fill(c);
}
void tower(D x,D y,D t){
 push(x,y);
 M(-28,2);L(-15,-112);L(15,-112);L(28,2);fill(0xffe8ad);
 M(9,-112);L(16,-112);L(28,0);L(13,0);fill(0xc08a86);
 for(int i=0;i<3;i++)rect(-4,-24-i*29,7,15,0x3b3860);
 rect(-21,-118,42,8,0xb43944);rect(-13,-141,26,23,0x3e3159);
 rect(-10,-138,20,16,0xffdc66);M(-22,-141);L(0,-161);L(22,-141);fill(0xca4844);
 D a=pow(max(0.,cos(2*t)),10);col(0xfffbb4,a*.34);oval(0,-130,36,36);pop();
}
void house(D x,D y,D s,int n,D t){
 push(x,y,0,s);
 int walls[]={0xf98b68,0xffc960,0x47bbaa};
 int dark[]={0xb84250,0xe58237,0x1b727b};
 rect(0,-281,225,281,walls[n]);rect(0,-282,225,18,dark[n]);
 for(int j=0;j<3;j++){
  D a=43+70*j;
  for(int k=0;k<2;k++){
   D b=-211+139*k;
   oval(a,b,26,29,0xffedbd);rect(a-26,b,52,64+k*8,0xffedbd);
   oval(a,b,20,22,0x293957);rect(a-20,b,40,60+k*12,0x293957);
   rect(a-16,b,13,49,0x407284);rect(a+3,b,13,49,0x34667b);
   rect(a-20,b+7,40,3,0xf6bf78);rect(a-2,b-22,4,74,0xf6bf78);
   if(!k){rect(a-31,b+54,62,10,dark[n]);for(int q=0;q<6;q++)oval(a-22+q*9,b+48+4*sin(q),9,8,q%2?0x356747:0x74aa41);}
  }
 }
 rect(-6,-139,237,9,0xffecbc);
 for(int j=0;j<12;j++){
  D a=j*19-2,b=-101+3*sin(3*t+.6*j+n);
  M(a,-129);L(a+19,-129);L(a+19,b);B(a+14,b+12,a+4,b+12,a,b);fill(j%2?0xffedbc:dark[n]);
 }
 M(-12,-281);L(21,-333);L(198,-333);L(240,-281);fill(0x96364a);
 for(int i=0;i<6;i++)rect(18-i*5,-332+i*9,183+i*10,5,0xdf5943);
 rect(-12,-285,252,8,0xffdc8d);
 pop();
}
void shore(D t,bool town){
 setting=town?5:7;
 D sun=town?862:510,sy=town?103:184+3.2*(t-15);
 P g=cairo_pattern_create_linear(0,0,0,356);
 stop(g,0,town?0x369fde:0x7257b0);stop(g,.58,town?0x88e3ed:0xff7979);stop(g,1,town?0xffefa1:0xffd574);use(g);cairo_paint(c);
 for(int i=0;i<9;i++){
  D x=fmod(150+i*349+(13+i)*t,1780.)-250,y=55+(i*73)%181;
  push(x,y,0,.55+.27*(i%3));col(town?0xfff9e4:0xffceb2,.58);
  oval(0,0,145,10);oval(-47,-14,44,19);oval(2,-28,47,33);oval(51,-13,42,18);pop();
 }
 g=cairo_pattern_create_radial(sun,sy,34,sun,sy,207);
 stop(g,0,0xffe777,.89);stop(g,1,0xffab53,0);use(g);oval(sun,sy,210,210);
 oval(sun,sy,town?45:64,town?45:64,0xfff7ae);
 for(int j=0;j<3;j++){
  M(0,380);for(int x=0;x<=1280;x+=4)L(x,297+19*j+23*sin(x*.008+j)+10*cos(x*.022+j));
  L(1280,380);fill(town?0x559ba8+j*0x060504:0xa15b89-j*0x160904);
 }
 tower(1012,297,t);
 for(int j=0;j<39;j++)oval(914+6*j,327,22,13+32*pow(sin(.085*j),2)+8*sin(j*3.1),0x294966);
 grad(332,187,0x147492,town?0x5bddca:0x54c3bc);rect(0,332,1280,202);
 srand(733);
 for(int i=0;i<390;i++){
  D x=rnd()*1280,y=rnd()*165;col(0xfffad1,.22+.18*sin(4*t+i));
  oval(x+16*sin(1.6*t+i),335+y,5+rnd()*32,.55+y*.008);
 }
 for(int i=0;i<114;i++){
  D y=rnd()*161;col(0xffe892,.51+.43*sin(5*t+i));
  oval(sun+(rnd()-.5)*(100+1.1*y)+15*sin(3*t+i),334+y,4+rnd()*22,1.5);
 }
 for(int j=0;j<2;j++){
  push(fmod(170+650*j+t*(38-13*j),1550.)-125,365+30*j+4*sin(t*3+j),.076*sin(t*2+j),.68+.26*j);
  M(-43,0);L(50,0);L(29,13);L(-29,13);fill(0x56304d);
  rect(-2,-84,4,84,0x68324a);M(-6,-78);B(-20,-43,-47,-29,-44,-6);L(-6,-6);fill(0xffedc5);
  M(4,-68);L(39,-8);L(4,-8);fill(0xff7950);pop();
 }
 for(int n=0;n<4;n++){
  D u=fmod(.31*t+n*.25,1.),y=394+113*u;
  for(int k=0;k<2;k++){
   M(0,y+17);for(int x=0;x<=1280;x+=5)L(x,y+k*5+6*sin(.021*x+2*t+n)+3*cos(.037*x-t)+k*2*cos(.15*x+t));
   L(1280,y+20);col(k?0x168d9d:0xfffbe1,sin(3.14159*u)*.89);cairo_fill(c);
  }
 }
 grad(463,257,0xffcc80,0xd67751);
 M(0,720);for(int x=0;x<=1280;x+=5)L(x,490+8*sin(.014*x+t)+7*sin(2*t));L(1280,720);cairo_fill(c);
 for(int k=0;k<2;k++){
  M(0,462);for(int x=0;x<=1280;x+=4)L(x,485+9*sin(.014*x+t)+12*sin(2*t)+k*7+3*sin(x*.098+t*3));
  L(1280,462);col(k?0xfff9e1:0x48bccc,k?.44:.86);cairo_fill(c);
 }
 if(town){
  grad(453,251,0xf5c589,0xd48258);rect(0,451,1280,270);
  for(int i=0;i<12;i++){rect(574+63*i,419,8,37,0x865046);rect(574+63*i,415,63,7,0xffe5ae);}
  palm(579,448,1.12,.26,t);
  house(424,452,.69,2,t);house(222,467,.94,1,t);house(-38,483,1.17,0,t);
  for(int i=0;i<14;i++){
   D x=58+91*i,y=44+106*sin(x*.0025);
   M(x-44,44+106*sin((x-44)*.0025));L(x+47,44+106*sin((x+47)*.0025));stroke(0x544155,2);
   push(x,y,.31*sin(t*3+i*.5));M(-21,0);L(21,0);L(0,42+4*sin(t*3+i));fill(i%3==0?0xff4256:i%3==1?0xffce3d:0x13979c);pop();
  }
 }
 for(int i=0;i<200;i++){
  D x=1280*rnd(),y=527+188*rnd();col(i%2?0x8f4844:0xffedaa,.28);oval(x,y,1+13*rnd(),.5+1.5*rnd());
 }
 palm(1240,497,1.78,-.31,t);palm(1147,492,.94,.11,t);
 if(!town){palm(5,516,2.03,.42,t);palm(155,503,1.19,-.19,t);}
 for(int j=0;j<3;j++){
  D v=t-j*.53+2;
  bird(fmod(v*183,1630.)-160,155+39*j+25*sin(v*1.6),.46-.065*j,t+j*.36,j==1);
 }
 for(int side:{-1,1}){
  push(side==1?0:1280,720);cairo_scale(c,side,1);
  for(int i=0;i<22;i++){
   D h=1.8-i*.068;
   blade(i*8,25,.35+.82*cos(i*7)+.11*sin(3*t+i),h,0x84c241,0x095350);
   if(i%3==0){D x=i*8+6*sin(t*3+i),y=-26-34*h;
    for(int n=0;n<5;n++)oval(x+10*sin(n*tau/5),y+10*cos(n*tau/5),8,9,0xff5764);
    oval(x,y,6,6,0xffcf39);}
  }pop();
 }
}
}
