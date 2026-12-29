D lipForm=0;
// Dialogue cues are expressed in seconds. Target positions use the design grid.
struct Performance {
 D targetX=0,targetY=0,weight=0,speaking=0,alarm=0,joy=0;
 void cue(D t,D start,D end,D x,D y,bool self,D worry,D happy){
  D a=eased((t-start+.12)/.33)*(1-eased((t-end)/.36));
  if(a<=0)return;
  targetX+=a*x;targetY+=a*y;weight+=a;
  speaking+=a*self;alarm+=worry*a;joy+=happy*a;
 }
};
Performance acting;

void shadow(D x,D y,D s,D height,bool dusk){
 push(x,y+4);cairo_scale(c,s,.185*s);
 D radius=max(30.,98-height*.27/s);
 P a=cairo_pattern_create_radial(0,0,0,0,0,radius);
 stop(a,0,0x3d193b,.46);stop(a,.59,0x47203e,.27);stop(a,1,0x41233b,0);
 use(a);oval(0,0,radius,radius);
 pop();
 if(dusk){col(0x663456,.17);oval(x+(x-670)*.06,y+25,53*s,22*s,-1,.12);}
}

void scarf(D lean,D t){
 push(0,-110,lean);
 push(-35,6,.21*sin(4*t));
 grad(-8,41,0xff5540,0x9b173b);
 M(7,-8);B(-12,-12,-31,8,-40,9);L(-26,15);L(-28,28);B(-10,23,-2,14,7,-8);cairo_fill(c);
 pop();
 grad(-14,40,0xff7740,0xc0143f);
 M(-46,-11);B(-12,3,18,1,43,-14);L(43,4);B(28,16,14,26,3,39);B(-3,26,-39,16,-46,5);cairo_fill(c);
 M(-39,1);B(-20,12,15,13,38,-1);stroke(0xff9554,3);
 oval(-41,2,11,10,0xcc273e);
 pop();
}
void rabbitVest(D turn){
 for(int j:{-1,1}){
  push(0,-98);cairo_scale(c,j,1);
  grad(-4,80,0x24c7ab,0x096273);
  M(11,-6);B(17,9,24,16,15,65);L(44,59);B(49,24,37,-10,29,-11);cairo_fill(c);
  M(12,-4);B(19,17,23,27,16,63);stroke(0xffcf69,2.5);
  oval(24,44,3,3,0xffda6d);pop();
 }
}
void muzzle(bool hare,bool lion,bool fawn,int cream,D speech,D worry,D joy,D yaw){
 push(4*yaw,0);
 grad(8,46,0xfffcde,cream);oval(0,27,fawn?25:33,24);
 D rounded=max(0.,-lipForm),wide=max(0.,lipForm);
 D edge=34-joy*2+worry*3;
 D span=(11+joy*2-2*worry+3*wide)*(1-.51*rounded);
 D gap=speech*(10+3*rounded-2*wide);
 if(gap<.85){
  M(-span,edge);B(-5,edge+3-6*worry,5,edge+3-6*worry,span,edge);stroke(0x62253c,2.1);
 }else{
  M(-span,edge);B(-span*.5,edge+1-gap*.4,span*.5,edge+1-gap*.4,span,edge);
  B(span*.87,edge+gap+2,-span*.87,edge+gap+2,-span,edge);fill(0x51203a);
  if(gap>4)oval(0,edge+gap*.52,span*.49,gap*.18,0xf88787);
  if(hare&&!rounded)for(int i:{-1,1})oval(i*2.15,edge+.9,2.1,1.65,0xffffff);
  else if(wide>.33)oval(0,edge,span*.64,1.1,0xfffaec);
 }
 for(int j:{-1,1}){
  oval(j*10,23,fawn?11:14,9,cream);
  if(!fawn)for(int n=0;n<3;n++)oval(j*(14+4*n),21+n%2*4,1.1,1.2,0xbb7959);
 }
 grad(10,13,hare?0xff95ab:0x643440,hare?0xbf4372:0x25172c);
 M(-11,13);B(-11,7,11,7,11,13);B(10,21,1,24,0,24);B(-3,24,-10,21,-11,13);cairo_fill(c);
 oval(-3,12,3,1.5,0xffcfd2);
 pop();
}

void cartoonEye(int j,int kind,D yaw,D pitch,D t,D worry,D joy,D speech){
 D blink=1-.98*pow(max(0.,cos(t*(2.02+.14*kind)+kind*2.3+1.7)),82);
 D width=1-.21*max(0.,j*yaw);
 push(j*21,-6);
 cairo_scale(c,width,1);
 D b=-23-4*worry-2*speech+sin(3*t+j)*.9;
 push(0,b,j*(.6*worry-.12-.16*joy));
 M(-10,2);B(-7,-5,7,-5,11,2);B(6,0,-4,0,-10,2);fill(0x522139);pop();
 if(kind==4&&worry>.32){
  col(0xb1f6ff,(worry-.32)*.86);oval(j*6,11+sin(t*5),5,3.2);
  col(0xffffff,(worry-.32)*.94);oval(j*7,11,2,1);
 }
 if(blink<.22||joy>.91){
  M(-12,1);B(-7,-7,8,-7,12,1);stroke(0x392034,3.3);
 }else{
  cairo_scale(c,1,blink*(1-.22*joy+.09*worry));
  oval(0,-1,14.4,17.7,0x512036);
  grad(-18,35,0xffedd8,0xffffff);oval(0,1,14.2,17);
  push(3*yaw,-2+pitch*3);
  grad(-11,26,0x201328,kind==1?0x257e91:0xad5421);
  oval(0,2,10.8,13.7);oval(0,1,8,10,0x24182f);
  oval(-3,-5,4,4,0xffffff);oval(5,5,2,2,0xffe8b2);pop();
 }
 pop();
}
