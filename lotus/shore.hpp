// A hermit crab can retreat completely inside its spiral shell.
void hermit(D x,D y,D s,D t,D reveal,D move,D wave){
 shadow(x,y,.72*s,0,false);
 push(x,y,0,s);
 D gait=sin(t*24)*move;
 if(reveal>.01){
  push(0,0);cairo_scale(c,1,reveal);
  for(int j:{-1,1})for(int k=0;k<3;k++){
   D f=sin(24*t+k*2.1+j)*move;
   M(j*16,-23);L(j*(31+k*8),-21+k*4);L(j*(34+k*9)+5*f,-2-6*max(f,0.));
   stroke(0xa52737,6);
  }
  pop();
 }
 push(-9,-40-20*reveal+2*gait,.075*gait+.08*sin(t*9)*(1-reveal));
 grad(-43,84,0xffed8b,0xcc543c);oval(0,0,49,42);
 for(int j=0;j<11;j++){
  D a=j*.53;M(30*cos(a),25*sin(a));L(48*cos(a+.16),41*sin(a+.16));stroke(0xffbd66,5);
 }
 for(int i=0;i<95;i++){
  D a=i*.12,r=2+.33*i;M(r*cos(a),.87*r*sin(a));L((r+.33)*cos(a+.12),.87*(r+.33)*sin(a+.12));stroke(0xb74442,4);
 }
 pop();
 if(reveal>.01){
  push(15,-3);cairo_scale(c,1,reveal);
  grad(-48,48,0xff7a42,0xd12341);oval(0,-24,34,21);
  for(int j:{-1,1}){
   oval(j*14,-42,6,13,0xee4937);oval(j*14,-53,12,14,0xfff7dd);
   oval(j*14+2,-54,7,9,0x322039);oval(j*14,-58,3,3,0xffffff);
   push(j*39,-21-11*wave);
   oval(0,0,12,11,0xc72d39);oval(-6,-7,6,10,0xff623d,-.45-wave*.4);
   oval(6,-7,6,10,0xff7945,.45+wave*.4);pop();
  }
  M(-8,-25);B(-4,-16,4,-16,8,-25);stroke(0x651f37,3);pop();
 }
 pop();
}
