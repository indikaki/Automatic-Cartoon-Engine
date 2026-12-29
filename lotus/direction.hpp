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
 if(p==2){
  D bounce=fmod(u*3,1.);
  oy=b==1?604-235*4*bounce*(1-bounce):604;
  if(b==2){oy-=100*eased(t/1.65)+115*abs(sin(tau*v))*(1-v);}
  if(b==3||b==4)oy=504;
  if(b==5){
   // Roll through the stones, then lift from the first point of contact.
   D roll=eased(t/1.62),lift=eased((t-1.62)/.78);
   ox+=88*roll;oy=504+100*roll-38*lift;
  }
  if(b==6){ox=827-162*s;oy=566-119*sin(s*tau*.5);}
 }else if(p==3){
  // Drop vertically, bounce on impact, then roll toward the catch.
  D fall=clamp(t/.83,0.,1.);
  ox=b<2?604:b==2?604+142*eased((t-.81)/1.17):746;
  oy=b<2?255:b==2?255+353*fall*fall-47*abs(sin(tau*eased((t-.83)/.88)))*(1-eased((t-.83)/.88)):608;
  if(b==5){
   ox=746;oy=608-95*eased((t-1.2)/1.2);
  }
  if(b==6)oy=513;
 }else{
  oy=295+69*sin(clockTime*4);ox+=51*sin(clockTime*3);
  if(b>=5){D f=b==5?s:1;ox+=(827-ox)*f;oy+=(484-oy)*f;}
 }
}
void drawObject(int p,int b,D t,D u){
 if(b==7)return;
 if(p==2||p==3){
  D ground=608;
  if(p==2 && b>=2 && b<=5)ground=528+100*(b==2?1-eased(t/1.65):b==5?eased(t/1.62):0);
  if(p==3)ground=632;
  D width=23/(1+max(0.,ground-oy-24)*.007);
  if(p==2||b<5){col(0x462334,.27);oval(ox,ground,width,5);}
 }
 if(p==2 && b>=2){
  for(int j:{-1,1}){grad(466,60,0x96ad9b,0x445463);oval(739+j*59,499,34,24,-1,.24*j);}
 }
 if(p==2){
  push(ox,oy,(b==3||b==4)?0:t*4);
  grad(-25,50,0xff7847,0xa61143);oval(0,0,24,24);
  M(-23,0);B(-10,-11,11,-11,23,0);B(8,-4,-7,-4,-23,0);fill(0xffdc69);
  oval(-8,-13,6,4,0xffffff);pop();
 }else if(p==3){
  if(b<=6){M(24,112);B(350,137,545,124,604,239);stroke(0x523044,14);
   for(int j=0;j<8;j++)blade(566+j*14,237-j*7,.72-j*.21,.67,0xa3dd28,0x076844);}
  D f=b==5?eased((t-.05)/1.15):b==6?1:0;
  if(f==0){push(ox,oy,.49,1.62);fruit(0,0,0);pop();}
  else for(int j:{-1,1}){push(ox+81*j*f,oy,j*.42);oval(0,0,14,23,0xe77720);oval(-3*j,0,11,20,0xffda49);pop();}
 }else{
  push(ox,oy,.27*sin(7*clockTime));
  for(int j:{-1,1}){push(0,0);cairo_scale(c,j*(.6+.39*cos(25*clockTime)),1);
   oval(14,-9,12,22,0x532459,.6);oval(14,-9,9,18,0xff9e14,.6);
   oval(13,11,11,10,0xe83160);oval(19,-15,4,5,0xfffce1);pop();}
  oval(0,0,3,14,0x3b1b3a);pop();
 }
}
