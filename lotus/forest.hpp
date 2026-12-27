// Included after the original Lotus drawing functions.
void forest_tree(D x,D y,D s,D t){
 push(x,y,0,s);
 grad(-260,260,0x93633d,0x493225);
 M(-30,0);B(-12,-90,-22,-180,-8,-270);L(15,-270);B(18,-170,12,-70,35,0);cairo_fill(c);
 for(int j=0;j<7;j++){D a=j*2.4;push(55*cos(a),-245+38*sin(a),.12*sin(t+j));grad(-65,130,0x9bdc69,0x18583b);oval(0,0,79,62);pop();}
 pop();
}
void forest_background(D t,int mode){
 bool dusk=mode==3;
 grad(0,720,dusk?0xe99b83:0x9bdde0,dusk?0xf5c77d:0xe5f1b3);cairo_paint(c);
 oval(950,100,65,65,dusk?0xffc56d:0xfff5c0);
 for(int j=0;j<3;j++){grad(180+j*45,280,0x83ae82-j*0x101000,0x326b50);M(0,490);for(int x=0;x<=1280;x+=8)L(x,230+j*60+40*sin(x*.008+j));L(1280,490);cairo_fill(c);}
 if(mode<2){grad(190,320,0x698a83,0x304d50);oval(920,350,155,180);grad(180,330,0xf2ffff,0x65bfc9);M(865,185);B(880,290,825,400,840,510);L(1000,510);B(960,380,970,280,955,185);cairo_fill(c);for(int j=0;j<22;j++){col(0xffffff,.3);oval(855+j*5,210+fmod(t*150+j*41,280.),2,30);}}
 grad(430,290,0x87b95b,0x315f3a);cairo_rectangle(c,0,430,1280,290);cairo_fill(c);
 for(int j=0;j<12;j++)forest_tree(j*119-40,465,.65+.2*sin(j*5),t);
 grad(470,250,0xc7b57c,0x82784d);oval(640,680,490,190);
 if(mode==2){grad(530,150,0x8e6945,0x47372b);oval(660,600,255,105);for(int j=0;j<12;j++)oval(480+j*30,590+20*sin(j+t),24,3,0xa17b50);}
 for(int j=0;j<100;j++){D x=fmod(j*137.5,1280.),y=500+fmod(j*71.,220.);if(x>350&&x<950)continue;push(x,y,.2*sin(t+j));M(-3,0);B(-15,-20,-9,-32,0,-43);B(8,-25,8,-12,3,0);fill(0x326e38);pop();}
}
void forest_animal(int kind,D x,D y,D s,D t,D mouth,int action=0){
 if(kind==3){bird(x,y,s,t,false);return;}
 if(action==1)y-=24*abs(sin(t*4));
 push(x,y,0,s);
 int fur[]={0x966044,0xc9b8a4,0xdca04d,0,0xb77a48};
 int k=fur[kind];
 col(0x263e30,.25);oval(0,4,66,12);
 D gait=sin(t*5)*4;
 for(int j:{-1,1}){grad(-65,65,k,0x594331);oval(j*27,-29+gait*j,19,35);oval(j*28,0,23,10,k);}
 grad(-130,115,k,0x70503c);M(-39,-119);B(-72,-91,-60,-31,-35,-15);B(-10,1,32,-7,47,-31);B(68,-67,58,-111,32,-122);B(12,-135,-19,-135,-39,-119);cairo_fill(c);oval(0,-68,34,43,0xf2d4a1);
 if(kind==2){for(int j=0;j<15;j++){D a=j*tau/15;oval(51*cos(a),-145+51*sin(a),30,25,0x99552d,a);}}
 if(kind==1){for(int j:{-1,1}){push(j*25,-172,j*.18);grad(-65,80,0xf4e3d4,k);oval(0,-36,17,49);oval(0,-38,8,34,0xe8a4aa);pop();}}
 else {for(int j:{-1,1}){oval(j*38,-178,22,25,k);oval(j*38,-178,12,14,0xd8a28b);}}
 grad(-192,100,0xf3d5a4,k);M(-44,-171);B(-66,-147,-47,-112,-23,-102);B(0,-92,32,-103,46,-124);B(66,-156,42,-189,12,-194);B(-14,-199,-34,-187,-44,-171);cairo_fill(c);
 for(int j=0;j<12;j++){D a=j*.53;col(0xffe1b4,.16);oval(36*cos(a),-145+35*sin(a),6,2,-1,a);}
 col(0xffffff,.15);oval(-19,-174,20,8,-1,-.35);
 if(kind==4){for(int j:{-1,1}){push(j*25,-185,j*.3);oval(0,-15,9,25,0x70482e);pop();}}
 for(int j:{-1,1}){D blink=1-.93*pow(max(0.,cos(t*2.4)),100);push(j*20,-153);cairo_scale(c,1,blink);oval(0,0,12,15,0xfff9e9);oval(3,1,8,11,0x292b27);oval(5,-4,3,3,0xffffff);pop();}
 grad(-144,35,0xffedce,0xc99d72);oval(0,-127,30,19);oval(0,-136,12,7,0x49342d);oval(0,-116,12,2+8*mouth,0x673c35);
 for(int j:{-1,1}){push(j*46,-91,j*(action==2?(.95+.3*sin(t*7)):action==3?(.8+.18*sin(t*12)):(.2+.12*sin(t*3))));grad(-12,65,k,0x76503b);oval(0,22,15,37);pop();}
 pop();
}

void forest_props(int mode,D t,D u){
 if(mode==0){for(int j=0;j<8;j++){D x=100+j*145+25*sin(t+j),y=340+50*sin(t*2+j);push(x,y);for(int k:{-1,1})oval(k*9,0,8+4*abs(sin(t*15)),12,j%2?0xffb83d:0xf68bba,k*.4);oval(0,0,2,9,0x503831);pop();}}
 if(mode==1){push(470,350);for(int j=0;j<5;j++)oval(0,j*12,32-3*abs(j-2),12,0xdba64b);oval(0,35,8,5,0x51321d);pop();}
 if(mode==2){col(0x765332);cairo_set_line_width(c,12);M(250,540);B(370,530,520,560,690-180*u,550-100*u);cairo_stroke(c);col(0xc7a36a);cairo_set_line_width(c,3);M(250,537);B(370,527,520,557,690-180*u,547-100*u);cairo_stroke(c);}
 if(mode==3){oval(640,665,130,24,0x9a7144);for(int j=0;j<12;j++)oval(550+j*16,650+7*sin(j),12,13,j%2?0xe6aa32:0xc74b39);}
}
