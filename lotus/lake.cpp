#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std;
using P=void*; using D=double;
extern "C" {
P cairo_image_surface_create(int,int,int);unsigned char*cairo_image_surface_get_data(P);P cairo_create(P);P cairo_pattern_create_linear(D,D,D,D);P cairo_pattern_create_radial(D,D,D,D,D,D);
void cairo_pattern_add_color_stop_rgba(P,D,D,D,D,D),cairo_pattern_destroy(P),cairo_set_source(P,P),cairo_set_source_rgba(P,D,D,D,D),cairo_move_to(P,D,D),cairo_line_to(P,D,D),cairo_curve_to(P,D,D,D,D,D,D),cairo_arc(P,D,D,D,D,D),cairo_fill(P),cairo_save(P),cairo_restore(P),cairo_scale(P,D,D),cairo_rotate(P,D),cairo_translate(P,D,D),cairo_paint(P),cairo_surface_flush(P);}
P c;const D tau=6.283185307;
#define M(x,y) cairo_move_to(c,x,y)
#define L(x,y) cairo_line_to(c,x,y)
#define B(...) cairo_curve_to(c,__VA_ARGS__)
#define RGB(k) ((k)>>16)/255.,(((k)>>8)&255)/255.,((k)&255)/255.
void col(int k,D a=1){cairo_set_source_rgba(c,RGB(k),a);}
void fill(int k){col(k);cairo_fill(c);}
void push(D x,D y,D a=0,D s=1){cairo_save(c);cairo_translate(c,x,y);cairo_rotate(c,a);cairo_scale(c,s,s);}
void pop(){cairo_restore(c);}
void oval(D x,D y,D w,D h,int k=-1,D a=0){push(x,y,a);cairo_scale(c,w,h);cairo_arc(c,0,0,1,0,tau);pop();if(k>=0)col(k);cairo_fill(c);}
void stop(P p,D u,int k,D a=1){cairo_pattern_add_color_stop_rgba(p,u,RGB(k),a);}
void use(P p){cairo_set_source(c,p);cairo_pattern_destroy(p);}
void grad(D y,D h,int a,int b){P p=cairo_pattern_create_linear(0,y,0,y+h);stop(p,0,a);stop(p,1,b);use(p);}
D rnd(){return rand()/(D)RAND_MAX;}
void bird(D x,D y,D s,D t,bool pink){
D f=sin(t*21),w=cos(t*21);
push(x,y+5*f,-.08+.06*w,s);
int dark=pink?0x922e63:0x183987,mid=pink?0xe34864:0x1368c5,light=pink?0xff9168:0x48dafa;
auto wing=[&](bool far){
push(far?9:-11,far?-6:0,1.15*f+.12,far?.87:1);
for(int j=0;j<5;j++){push(0,0,.36-.16*j);D len=77-j*7;
M(0,-6);B(-26,-21,-len+10,-6,-len,-12);B(-len+6,6,-22,19,0,6);fill(far?dark:(j%2?mid:dark));pop();}
grad(-18,34,far?mid:light,far?dark:mid);oval(-18,0,31,17);if(!far)for(int j=0;j<3;j++)oval(-32+j*8,1+j*3,6,2,light,.35);pop();};
wing(true);
for(int i=0;i<3;i++){push(-31,0,.12+.2*i+w*.08);oval(-20,0,30,6,i==1?mid:dark);oval(-42,0,7,3,0xffda83);pop();}
grad(-22,50,mid,dark);oval(-4,0,44,28,-1,-.1);
grad(0,28,0xfff5ce,0xffbd71);oval(7,10,32,18,-1,-.16);
wing(false);
push(26,-20,.08*w);
for(int j=0;j<3;j++)oval(-14+j*6,-29,14,5,j==1?mid:light,.5+j*.23);
grad(-33,65,light,mid);oval(0,0,34,32);
oval(10,12,23,17,0xfff5dc);oval(-9,10,9,5,0xff987b);
D h=1-.94*pow(max(0.,cos(3*t)),140);push(10,-5);cairo_scale(c,1,h);oval(0,0,12,15,0xffffff);oval(3,1,9,12,0x142342);oval(6,-4,3.7,4,0xffffff);oval(0,5,1.8,2,0x98e4fe);pop();
M(24,7);B(32,-6,43,2,48,8);L(24,9);fill(0xffb427);M(25,9);L(45,9);B(36,14+4*w,30,17,25,9);fill(0xeb681c);
pop();pop();}
#include <cstring>
extern "C" void cairo_surface_mark_dirty(P),cairo_rectangle(P,D,D,D,D),cairo_clip(P),cairo_stroke(P),cairo_set_line_width(P,D);
void ring(D x,D y,D r,D a){
push(x,y);cairo_scale(c,1,.165);col(0xfffbcf,a);cairo_set_line_width(c,3);cairo_arc(c,0,0,r,0,tau);cairo_stroke(c);pop();}
void palm(D x,D y,D s,D lean,D t){
push(x,y,lean,s);
M(-10,0);B(4,-48,14,-105,5,-166);L(13,-166);B(22,-90,15,-36,10,0);fill(0x273452);
for(int j=-4;j<=4;j++){
push(8,-163,j*.56+.065*sin(2*t+j),.8+.17*cos(4*j));M(0,0);B(-19,-26,-4,-71,35,-89);B(16,-73,15,-40,0,0);fill(j%2?0x164256:0x1b5660);
for(int k=0;k<7;k++){push(k*k*.56,-12-k*11,.07*k);M(0,0);B(-9,-8,-19,-10,-26,5);L(0,6);fill(0x164256);pop();}pop();}pop();}
void jump(D t,D x,D y,D s){
push(x,y,0,s);
D u=t/1.25,xx=340*u,yy=-790*u*(1-u);
if(u>-.15&&u<1.16){
col(0x123751,.3);oval(xx,9,55-24*sin(3.14*u),7);
push(0,0);cairo_rectangle(c,-170,-350,730,350);cairo_clip(c);push(xx,yy,atan2(790*(2*u-1),340));
push(-40,0,.37*sin(18*t));for(int j:{-1,1}){push(0,0,j*.54);oval(-19,0,25,10,0xf14b31);oval(-27,0,13,3,0xffac3b);pop();}pop();
oval(-6,-26,24,11,0xff4c39,.18);grad(-32,64,0xff5226,0xffd72f);oval(0,0,47,31);oval(5,19,33,11,0xffefaa);
for(int j=0;j<3;j++)oval(-27+j*8,-9,2,7,0xffdf62,.23);
oval(-10,8,17,8,0xe74425,-.5+.4*sin(t*18));oval(21,-6,13,15,0xfffcdf);oval(25,-5,9,11,0x25213b);oval(28,-9,3,4,0xffffff);oval(23,-1,1.8,2,0xffffff);
M(31,9);B(36,14,40,12,43,9);B(39,19,33,17,31,9);fill(0x783428);pop();pop();}
for(int k=0;k<2;k++){D v=t-k*1.25;if(v<0||v>1.8)continue;
for(int j=0;j<3;j++){D z=v-j*.135;if(z>=0)ring(k*340,0,9+96*z,.84*max(0.,1-z/1.5));}
for(int n=0;n<26;n++){D a=sin(n*49.),b=cos(67*n),dy=430*v*v-(245+95*b)*v;if(dy<0){col(0xd3feff,.85);oval(k*340+a*(14+133*v),dy,2.4+b,5+2*b,-1,-a*(1-3*v));}}}
pop();}
void lotus(D x,D y,D s,D t){
push(x,y+3*sin(t*2+x),0,s);oval(0,6,76,17,0x0d3d52);grad(-15,32,0x82d765,0x13916b);oval(0,0,76,16);
push(0,-5,.06*sin(2*t+x));
for(int j=-4;j<=4;j++){push(0,0,j*.334,1-.069*abs(j));grad(-66,68,0xffedd9,0xe82c79);M(0,0);B(-23,-15,-13,-48,0,-68);B(13,-48,23,-15,0,0);cairo_fill(c);pop();}
oval(0,-12,17,9,0xffb642);for(int j=-2;j<=2;j++)oval(0,-3,9,23,0xff91ac,j*.63);pop();pop();}
int main(){P surf=cairo_image_surface_create(1,1920,1080);c=cairo_create(surf);cairo_scale(c,1.5,1.5);
for(int i=0;i<300;i++){D t=i/30.,sy=185+14*t;
P p=cairo_pattern_create_linear(0,0,0,395);stop(p,0,0x5753ab);stop(p,.41,0xf586a0);stop(p,.77,0xffba64);stop(p,1,0xffeb87);use(p);cairo_paint(c);
for(int j=0;j<8;j++){push(-118+j*203+t*(6+j),60+(j*73)%175,0,.59+.28*cos(7*j));col(0xffcdaf,.6);oval(0,0,144,7);oval(-30,-9,51,17);oval(12,-18,40,27);oval(56,-6,28,15);pop();}
p=cairo_pattern_create_radial(753,sy,79,753,sy,284);stop(p,0,0xffdd63,.93);stop(p,1,0xff964c,0);use(p);oval(753,sy,285,285);grad(sy-88,176,0xfffee0,0xffdb68);oval(753,sy,88,88);
srand(21);
for(int j=0;j<3;j++){D y=292+j*40;int a[]={0x97588a,0x5d5484,0x244360};grad(y-55,120,a[j],j==2?0x25656c:0xf49a81);M(0,420);for(int x=0;x<=1280;x+=4)L(x,y+42*sin(.006*x+3.22+j*.3)+13*cos(.016*x+j));L(1280,420);cairo_fill(c);}
for(int j=0;j<140;j++){D x=rnd()*1280,h=8+60*pow(abs(x-662)/665,2);oval(x,400,18+rnd()*24,h*(.5+rnd()),0x1c495b);}
palm(70,403,1.36,.27,t);palm(210,407,.9,-.11,t);palm(1200,408,1.16,-.28,t);palm(1240,407,.85,.09,t);
for(int j=0;j<2;j++){D v=t-.32-.89*j;bird(-145+215*v,157+55*sin(v*1.12)+j*47+12*sin(v*3),j?.77:1.03,v+j*.3,j);}
cairo_surface_flush(surf);auto data=cairo_image_surface_get_data(surf);
for(int r=0;r<480;r++){int shift=round((4+r*.05)*(sin(.12*r-4*t)+sin(.041*r+3*t)));int row=599-int(r*.94);auto q=data+(600+r)*7680;auto b=data+row*7680;memcpy(q,b,7680);memcpy(q+max(0,shift)*4,b+max(0,-shift)*4,7680-4*abs(shift));}cairo_surface_mark_dirty(surf);
p=cairo_pattern_create_linear(0,400,0,720);stop(p,0,0xe6c6ad,.26);stop(p,.55,0x206485,.58);stop(p,1,0x08274d,.92);use(p);cairo_rectangle(c,0,400,1280,320);cairo_fill(c);
for(int j=0;j<340;j++){D x=rnd()*1280,y=rnd()*320;col(0xffeabc,.16+.13*sin(t*3+j));oval(x+10*sin(t+j),400+y,5+31*rnd(),.5+rnd());}
for(int j=0;j<110;j++){D y=rnd()*315,x=753+(rnd()-.5)*(90+y*.83);col(0xffeb92,.45+.43*sin(5*t+j));oval(x+12*cos(3*t+j),402+y,4+21*rnd(),1.4);}
jump(t-1.85,295,516,.84);jump(t-5.68,524,578,1.16);
lotus(244,563,.56,t);lotus(1042,525,.64,t);lotus(952,622,1,t);lotus(362,675,1.32,t);lotus(1124,685,1.42,t);
for(int j=0;j<210;j++){D x=rnd()*1350-30,h=18+pow(abs(x-640)/660.,5)*305*rnd(),b=h*(.66*rnd()-.33+.11*sin(t*2+x*.02));M(x-11,737);B(x,732-h*.67,x+b*.7,737-h,x+b,737-h);B(x+b*.55,737-h*.75,x+13,737-h*.32,x+10,737);fill(j%2?0x073b49:0x0c5360);if(j%9==0&&h>85)oval(x+b,737-h,7,27,0x521f40,b/h);}
for(int j=0;j<40;j++){D x=rnd()*1280+16*sin(t+j),y=495+rnd()*235+13*cos(t*2+j),a=.5+.5*sin(3*t+j);col(0xffdb54,a*.17);oval(x,y,9,9);col(0xfffa91,a);oval(x,y,2.5,2.5);}
cairo_surface_flush(surf);fwrite(data,4,1920*1080,stdout);}}
