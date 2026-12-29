// The nose anchor is recorded in device space under the animated head transform.
void lightPool(D x,D y,D size,D opacity){
 P halo=cairo_pattern_create_radial(x,y,0,x,y,size);
 stop(halo,0,0xfffea3,opacity);stop(halo,.34,0xffdf39,opacity*.47);
 stop(halo,1,0xffaf1b,0);use(halo);oval(x,y,size,size);
}
void lantern(D x,D y,D power,D scale,D t,bool rest){
 push(x,y,rest?-.12:.26*sin(t*5),scale);
 lightPool(0,0,72,.22+.62*power);
 for(int j:{-1,1}){
  M(j*3,-10);L(j*8,-18);stroke(0x302547,1.5);
  D flap=rest?.33:.57+.42*sin(t*33);
  col(0xc3ffff,.85);oval(j*(6+flap*6),-4,4+flap*4,9,j*.67);
 }
 oval(0,0,8,12,0x433055);oval(0,-9,8,7,0x27233e);
 for(int j:{-1,1})oval(j*3,-9,1.5,2,0xffffff);
 oval(0,4,7,8,0xca8520);
 col(0xffff70,.52+.48*power);oval(0,4,7,8);
 col(0xffffff,.55+.45*power);oval(-1,3,4.3,5);
 pop();
}
void moonStage(int b,D t,D u){
 col(0x11154b,.33);cairo_paint(c);
 for(int i=0;i<76;i++){
  D x=240+fmod(179.13*i,800.),y=16+fmod(51.7*i,193.);
  D a=.54+.44*sin(i*43+clockTime*2.3);
  col(0xfff6cf,a);oval(x,y,1.7,1.7);
  if(i%8==1){oval(x,y,.8,5);oval(x,y,4,.8);}
 }
 branch(961,248,clockTime);
 ox=593+36*sin(clockTime*2);oy=321;
 if(b==0){ox=32+525*eased(u);oy=421-129*sin(u*3.14159);}
 if(b==1){ox=557+92*sin(u*tau);oy=421-159*eased(u)+49*sin(u*tau);}
 if(b>=2&&b<=6){ox=739;oy=431;}
 if(b>=7){ox=608;oy=227;}
}
void moonLights(int b,D t,D u){
 D nx=noseX,ny=noseY;cairo_device_to_user(c,&nx,&ny);ny-=12;
 D x=ox,y=oy;
 if(b==2){
  D a=eased(t/1.7);
  x=557+(nx-557)*a;y=262+(ny-262)*a-68*sin(a*tau*.5);
 }
 if(b>=3&&b<7){x=nx;y=ny;}
 if(b>=7){
  D a=b==7?eased(t/2.25):1;
  x=nx+(608-nx)*a-81*sin(a*tau*.5)+9*sin(clockTime*4)*a;
  y=ny+(232-ny)*a-36*sin(a*tau*.5)+13*sin(clockTime*2.6)*a;
 }
 D power=.51+.49*sin(clockTime*5.3);
 if(b==5)power=.12+.88*pow(max(0.,cos((t-.73)*tau/1.47)),2);
 bool rest=(b==2&&t>1.7)||(b>2&&b<7);
 if(rest)lightPool(nx,ny,137,.43*power);
 if(b>=6){
  for(int j=0;j<65;j++){
   D a=tau*j/65, delay=fmod(j*.67,1.);
   D s=b==6?eased((t-delay*1.85)/2.36):1;
   D h=b==8?eased((t-delay*.55)/1.92):0;
   D xx=640+450*cos(3.03*j)+22*sin(clockTime*1.4+j),yy=198+135*sin(j*1.87)+27*cos(clockTime*2+j);
   D xx2=608+193*pow(sin(a),3),yy2=201-10*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a));
   D px=xx+(xx2-xx)*h+(j%2?1:-1)*(1-s)*204;
   D py=yy+(yy2-yy)*h+(1-s)*208+3*sin(j+clockTime*4);
   D v=(.63+.36*sin(3*clockTime+j*9))*s;
   lightPool(px,py,18+14*v,v);col(0xfffe8d,s);oval(px,py,1+3*v,1+3*v);
  }
 }
 lantern(x,y,power,rest?.80:1.16,clockTime,rest);
}
