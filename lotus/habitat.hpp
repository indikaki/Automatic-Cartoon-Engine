// Scene details are drawn in depth order, sharing the Lotus palette.
void canopy(D t){
 for(int side:{-1,1}){
  push(640+side*638,0);cairo_scale(c,-side,1);
  for(int n=0;n<5;n++){
   D x=42+n*57,h=84+64*sin(n*4+side),dx=9*sin(t*1.6+n);
   M(x,0);B(x+12,h*.6,x-15,h*.7,x+dx,h);stroke(0x144c46,3);
   for(int j=0;j<5;j++)blade(x+dx*j/5,h*(.45+.13*j),(j%2?1:-1)*2.2+.14*sin(t+j),.23+.06*sin(n+j),0x97dc55,0x116354);
  }
  for(int n=0;n<29;n++){
   D x=10+n*10,y=42+21*sin(n*.3);
   blade(x,y,2.72+sin(4*n)+.09*sin(2*t+n),.36+.19*cos(n),n%2?0x50b857:0x72c942,0x094b46);
  }
  pop();
 }
}
void shoreline(D t,int mode){
 if(mode<2){
  push(mode?805:938,419,0,mode?1.22:.89);
  for(int side:{-1,1}){
   for(int j=0;j<7;j++){
    D x=side*(104+19*j),y=4+9*sin(5*j);
    grad(y-32,46,0x88ac98,0x284455);oval(x,y,26+6*cos(j),21+11*sin(j));
    oval(x,y-13,22,6,0x8fc94e);
    for(int k=0;k<4;k++)blade(x,y-12,(k-2)*.46+.09*sin(t+j),.28+.17*cos(k+j),0xb8de4e,0x1e8759);
   }
   for(int j=0;j<22;j++){
    D v=fmod(t*1.45+j*.274,1.);
    col(0xe1ffff,1-v);oval(side*(75+v*(30+j*2)),5-142*v*(1-v),2+j%3,3);
   }
  }
  for(int i=0;i<5;i++){D u=fmod(t*.72+.2*i,1.);ring(0,13+16*u,37+109*u,.68*(1-u));}
  pop();
 }
 for(int side:{-1,1})for(int j=0;j<38;j++){
  D x=640+side*(172+j*11),y=497-50*pow(j/38.,2);
  blade(x,y,.74*sin(j*7)+.16*sin(t*2+j),.17+.17*(1+cos(j)),0xdaf66d,0x248655);
  if(j%7==0)oval(x,y-31,4,11,0x9d5636,.12*sin(t*2+j));
 }
}
void flock(D t){
 // Distinct crossings separated by clear sky, never orbiting the speaker.
 for(int n=0;n<3;n++){
  D seconds=t-1.9-.36*n;
  if(seconds<0)continue;
  int pass=int(seconds/10);
  D x=fmod(seconds,10.)*(289+n*9)-100;
  if(x>1380)continue;
  D dir=pass%2?-1:1;
  push(dir>0?x:1280-x,96+n*21+24*sin(.005*x+n*.35));
  cairo_scale(c,dir,1);
  wingFold=0;voiceLevel=0;bird(0,0,.27+.045*n,seconds+.19*n,n==1);
  pop();
 }
}
void branch(D x,D y,D t){
 // The top surface of the final horizontal twig is y.
 D side=x<640?-1:1;
 push(x,y);cairo_scale(c,side,1);
 D end=side<0?x-55:1225-x;
 end=max(120.,end);
 grad(-65,94,0x945137,0x452439);
 M(-58,1);B(34,-4,end*.7,8,end,-95);L(end,-41);
 B(end*.7,21,48,18,-58,8);cairo_fill(c);
 M(-48,2);B(50,-1,end*.74,2,end,-86);stroke(0xc97845,3);
 for(int j=0;j<4;j++){
  D z=80+(end-80)*j*.21;
  push(z,-.56*pow(z/end,3)*90,0,.82);
  for(int k=0;k<4;k++)blade(0,0,1.23+.42*k+.075*sin(t*2+j+k),.49+.19*cos(j+k),k%2?0xb0dc4b:0x68c34b,0x176c4a);
  if(j%2)for(int k=0;k<3;k++)oval(7*k,19+6*sin(2*k),6,7,0xf25750);
  pop();
 }
 pop();
}

void sunlight(D t,bool dusk){
 // Layer shafts and warm patches behind the performers.
 for(int j=0;j<5;j++){
  D x=410+97*j+7*sin(t*.54+j),dx=(x-755)*.94;
  P shaft=cairo_pattern_create_linear(x,72,x+dx,555);
  stop(shaft,0,0xfff2ae,.015);stop(shaft,.46,0xfff4ae,dusk?.095:.145);stop(shaft,1,0xffe9ab,0);use(shaft);
  M(x,54);L(x+23,54);L(x+dx+109,580);L(x+dx-45,580);cairo_fill(c);
 }
 for(int side:{-1,1}){
  push(640+side*665,595);cairo_scale(c,1,.59);
  P shade=cairo_pattern_create_radial(0,0,12,0,0,488);
  stop(shade,0,0x142943,.57);stop(shade,1,0x0b3843,0);use(shade);oval(0,0,488,488);pop();
  for(int n=0;n<64;n++){
   D x=640+side*(242+fmod(n*337.,436.)),y=504+fmod(77.*n,225.);
   if(x>630&&x<1060&&y>503&&y<708)continue;
   col(0xffe99a,.095+.046*sin(t*2+n));oval(x+4*sin(t+n),y,13+n%25,4+n%7,-1,side*.19);
  }
 }
}
void bank(D t){
 for(int j:{-1,1})for(int q=0;q<29;q++){
  D x=640+j*(144+q*16),y=525+q*q*.081;
  push(x,y,.04*sin(t+q),.34+.18*cos(q));
  for(int k=-2;k<3;k++)blade(0,0,k*.48+.13*sin(t*3+k),.57+.21*sin(q+k),k%2?0xbbde4c:0x8fcb41,0x478342);
  if(q%3==0){
   for(int k=0;k<5;k++)oval(8*cos(k*tau/5),-32+8*sin(k*tau/5),9,5,q%2?0xff8070:0xfffbe6,k*tau/5);
   oval(0,-32,5,5,0xffae23);
  }
  pop();
 }
}
