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

void world_background(D t,int mode){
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
 push(x,y,0,s);col(0x263e30,.25);oval(0,4,75,12);
 if(kind==5){
 for(int j:{-1,1}){push(j*19,-62,j*.28*sin(t*6)*(action==4));grad(0,65,0x526d94,0x263b60);oval(0,30,14,38);oval(8,64,21,9,0x44362e);pop();}
 grad(-150,100,0x79b9c7,0x346b83);M(-35,-145);B(-48,-120,-35,-80,-29,-62);L(29,-62);B(35,-90,48,-120,35,-145);fill(0x568ea6);
 for(int j:{-1,1}){push(j*35,-135,j*(.25+.35*sin(t*6)*(action==4)));grad(0,75,0xf3c9a3,0xb77b5d);oval(0,28,11,34);pop();}
 grad(-220,90,0xffdfb9,0xc58a67);oval(0,-180,39,45);M(-38,-180);B(-55,-240,45,-244,40,-177);B(20,-211,-10,-205,-38,-180);fill(0x49382e);
 for(int j:{-1,1}){oval(j*14,-181,8,10,0xfff9ec);oval(j*14+2,-181,4,6,0x302c28);}oval(0,-159,10,2+6*mouth,0x884b45);
 }else{
 grad(-100,100,0xe9a357,0x9c3e32);M(-105,-15);L(-105,-55);L(-55,-67);L(-25,-108);L(48,-108);L(78,-65);L(108,-50);L(108,-15);cairo_fill(c);
 M(-45,-67);L(-19,-98);L(15,-98);L(15,-67);fill(0xb9e2ed);M(23,-98);L(43,-98);L(65,-67);L(23,-67);fill(0x9fc8dc);
 for(int j:{-1,1}){push(j*65,-13,t*5);oval(0,0,25,25,0x30343a);oval(0,0,13,13,0xaeb9bc);oval(0,0,3,11,0x5a646c);pop();}
 }
 pop();
}
