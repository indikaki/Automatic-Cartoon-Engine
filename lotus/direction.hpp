void shotZoom(D x,D y,D z,D a){
 z=1+(z-1)*a;
 D w=640/z,h=360/z;
 cairo_translate(c,640-z*clamp(x,w,1280-w),360-z*clamp(y,h,720-h));
 cairo_scale(c,z,z);
}
D ox,oy;
void trackObject(int p,int b,D t,D u){
 D v=eased(t/1.65),s=eased(t/2.4);
 ox=b<2?604:b==2?604+135*v:739;
 oy=480;
 if(p==1){
  oy=b<2?256-37*sin(t*3):b==2?256-68*v:b<5?188:b==5?188+175*s:363;
  ox+=34*sin(t*2)*sin(u*3.14159);
 }else if(p==2){
  oy=b<2?613-231*abs(sin(6.283185*u*3)):b==2?613-187*abs(sin(6.283185*v))*(1-v):613;
  if(b==5){ox+=103*s;oy-=98*sin(s*3.14159);}
  if(b==6){ox=842-192*s;oy-=174*sin(s*3.14159);}
 }else if(p==3){
  oy=b<2?255:b==2?255+353*v*v:608;
  if(b>=5)oy-=95*(b==5?s:1);
 }else{
  oy=302+93*sin(t*4);ox+=78*sin(t*3);
  if(b>=5){D f=b==5?s:1;ox+=(838-ox)*f;oy+=(514-oy)*f;}
 }
}
void drawObject(int p,int b,D t,D u){
 if(b==0||b==7)return;
 if(p==1){
  D x=b==1?513:b<5?ox-86:824;
  if(b==5){D f=eased(t/2.4);x=653+171*f; D a=eased(t/.52),h=541-236*(1-a);push(x-48+325*(1-a)+327*eased((t-2.42)/.78),h-7-350*eased((t-2.42)/.78),0,.82);cairo_scale(c,t<.5?-1:1,1);bird(0,0,1,t,false);pop();}
  M(ox,oy+38);B(ox+51,oy+89,x-69,482,x,541);stroke(0x62412f,2.4);
  push(ox,oy,.19*sin(t*4));
  for(int j:{-1,1}){
   M(0,-58);L(47*j,-7);L(0,61);fill(j==1?0xf74555:0xffc42b);
   M(0,0);L(47*j,-7);L(0,61);fill(j==1?0xff852e:0x1fbbb3);
  }
  for(int i=0;i<4;i++){D x=12*sin(t*5+i),y=67+16*i;M(x-9,y-6);L(x+9,y+6);L(x+9,y-6);L(x-9,y+6);fill(0xe9265d);}pop();
 }else if(p==2){
  push(ox,oy,t*4);
  grad(-25,50,0xff7847,0xa61143);oval(0,0,24,24);
  M(-23,0);B(-10,-11,11,-11,23,0);B(8,-4,-7,-4,-23,0);fill(0xffdc69);
  oval(-8,-13,6,4,0xffffff);pop();
 }else if(p==3){
  if(b<=2){M(1260,112);B(847,176,775,117,604,239);stroke(0x523044,14);
   for(int j=0;j<8;j++)blade(566+j*14,237-j*7,.72-j*.21,.67,0xa3dd28,0x076844);}
  D f=b==5?eased((t-1.25)/1.1):b==6?1:0;
  if(f==0){push(ox,oy,.49,1.62);fruit(0,0,0);pop();}
  else for(int j:{-1,1}){push(ox+101*j*f,oy,j*.42);oval(0,0,14,23,0xe77720);oval(-3*j,0,11,20,0xffda49);pop();}
 }else{
  push(ox,oy,.27*sin(7*t));
  for(int j:{-1,1}){push(0,0);cairo_scale(c,j*(.6+.39*cos(25*t)),1);
   oval(14,-9,12,22,0x532459,.6);oval(14,-9,9,18,0xff9e14,.6);
   oval(13,11,11,10,0xe83160);oval(19,-15,4,5,0xfffce1);pop();}
  oval(0,0,3,14,0x3b1b3a);pop();
 }
}
