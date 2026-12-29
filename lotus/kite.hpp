// The same world-space point drives the talons, the string end and the paw.
struct KiteRig {
 D x,y,hx,hy,bx,by,fold,catchWeight,share,sway;
 static D mix(D a,D b,D u){return a+(b-a)*u;}
 void sample(int b,D t,D clock){
  const D pi=tau*.5;
  D loose=b<2?0:b==2?eased(t/1.67):1;
  D approach=b<5?0:b==5?eased((t-.16)/1.36):1;
  D carry=b<5?0:b==5?eased((t-1.84)/1.87):1;
  D back=b<5?0:b==5?eased((t-4.07)/1.42):1;
  catchWeight=b<5?0:b==5?eased((t-2.72)/.99):1;
  share=b<6?0:b==6?eased((t-1.22)/.65):1;
  sway=sin(clock*1.71);
  x=600+84*loose+107*carry+23*sway;
  y=226-91*loose+45*carry+12*sin(clock*2.1);
  if(b==0)x-=302*(1-eased(t/1.95));
  // The ribbon rises on release and drifts while the friends talk.
  D freeX=729+16*sin(clock*2.33),freeY=327+13*cos(clock*2.41);
  hx=mix(freeX,827,carry)-18*sin(pi*carry);
  hy=mix(freeY,524,carry)-32*sin(pi*carry)+9*sway*share;
  bx=mix(930,hx,approach)+14*sin(pi*approach);
  by=mix(143,hy-32,approach)-61*sin(pi*approach);
  // Clear the bear before moving right, then pass to the right of the sail.
  bx=mix(bx,930,eased((back-.23)/.72))-20*pow(sin(pi*min(1.,back/.45)),2);
  x-=54*sin(pi*back);
  by=mix(by,143,back)-54*sin(pi*back);
  fold=1-eased(t/.35)+eased((t-5.10)/.39);
  if(b!=5)fold=1;
  if(b<=2){
   hx=mix(440+77*1.13,freeX,loose)+64*sin(pi*loose);
   hy=mix(522,freeY,loose);
  }
 }
 void fly(D clock){
  push(bx,by);cairo_scale(c,-1,1);
  for(int j:{-1,1}){
   M(j*10,12);L(j*5,32);L(j*5+6,35);stroke(0xae4526,4);
   oval(j*5,32,5,3,0xffb039);
  }
  wingFold=fold;bird(0,0,.82+.21*fold,clock,false);wingFold=0;pop();
 }
 void draw(int b,D t,D clock){
  if(b==0||b==1){hx=pawX;hy=pawY;}
  D endX=mix(hx,775,share),endY=mix(hy,503+10*sway,share);
  D bend=17+11*sway;
  for(int pass:{0,1}){
   M(x,y);B(x+bend,y+(endY-y)*.35,endX-bend,endY-53,endX,endY);
   if(share>0)L(hx,hy);
   stroke(pass?0xfff6cc:0x6d3838,pass?1.6:3.8);
  }
  // A small wooden bobbin makes the catch legible in a wide shot.
  push(hx,hy,-.14+.14*sway);
  grad(-7,14,0xffec8d,0xd05c26);oval(0,0,16,7);
  for(int j:{-1,1})oval(14*j,0,3,10,0x85342d);
  for(int j=-2;j<=2;j++){M(j*3,-5);L(j*3,5);stroke(0xfff8cd,2);}
  pop();
  push(x,y,.16*sway);
  for(int j:{-1,1}){
   M(0,-58);L(47*j,-7);L(0,61);fill(j==1?0xf74555:0xffc42b);
   M(0,0);L(47*j,-7);L(0,61);fill(j==1?0xff852e:0x1fbbb3);
   M(0,-58);L(47*j,-7);L(0,61);stroke(0x91384a,2);
  }
  M(0,-58);L(0,61);M(-46,-7);L(0,0);L(46,-7);stroke(0xffefad,2);
  D prev=0;
  for(int i=0;i<4;i++){
   D dx=(8+i*5)*sin(clock*5-i*.83),dy=74+16*i;
   M(prev,dy-16);L(dx,dy);stroke(0x993450,2);prev=dx;
   M(dx-10,dy-6);L(dx+10,dy+6);L(dx+10,dy-6);L(dx-10,dy+6);fill(i%2?0xffad20:0xe9265d);
  }
  pop();
 }
} kite;
