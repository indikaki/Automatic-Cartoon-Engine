#include <cairo.h>
#include <cmath>
#include <cstdio>
#include <cstdlib>
void color(cairo_t*c,double r,double g,double b){cairo_set_source_rgb(c,r,g,b);}
void oval(cairo_t*c,double x,double y,double w,double h){cairo_save(c);cairo_translate(c,x,y);cairo_scale(c,w,h);cairo_arc(c,0,0,1,0,6.2831853);cairo_restore(c);cairo_fill(c);}
int main(int argc,char**argv){int n=argc>1?atoi(argv[1]):300;auto*s=cairo_image_surface_create(CAIRO_FORMAT_RGB24,1920,1080);auto*c=cairo_create(s);
for(int f=0;f<n;f++){double t=f/30.;cairo_save(c);cairo_scale(c,1.5,1.5);auto*p=cairo_pattern_create_linear(0,0,0,470);cairo_pattern_add_color_stop_rgb(p,0,.26,.55,.79);cairo_pattern_add_color_stop_rgb(p,1,1,.81,.49);cairo_set_source(c,p);cairo_paint(c);cairo_pattern_destroy(p);
color(c,1,.89,.48);oval(c,920,220-3*t,65,65);
for(int i=0;i<5;i++){double x=fmod(i*290+12*t,1500)-100;color(c,.96,.95,.85);oval(c,x,100+i%2*45,80,20);oval(c,x+20,85+i%2*45,45,32);}
for(int i=0;i<8;i++){color(c,.18,.44,.39);oval(c,i*220,465,210,110+i%3*30);}
color(c,.22,.59,.56);cairo_rectangle(c,0,445,1280,275);cairo_fill(c);
for(int i=0;i<70;i++){double y=455+i*3.8,x=fmod(i*137+sin(t+i)*18+1280,1280);color(c,.48,.76,.69);oval(c,x,y,18+i%9*4,1.4);}
for(int i=0;i<12;i++){double x=40+i*109,y=560+i%3*42;color(c,.16,.42,.22);oval(c,x,y,31,9);color(c,.96,.43,.64);for(int j=-2;j<=2;j++)oval(c,x+j*8,y-9-abs(j)*-3+sin(t+i)*2,7,12);color(c,1,.8,.3);oval(c,x,y-5,6,4);}
for(int i=0;i<3;i++){double x=fmod(t*65+i*110,1450)-80,y=170+i*28+sin(t+i)*8; color(c,.16,.22,.25);cairo_set_line_width(c,4);cairo_move_to(c,x-20,y+sin(t*8)*12);cairo_curve_to(c,x-10,y-12,x-5,y-8,x,y);cairo_curve_to(c,x+5,y-8,x+10,y-12,x+20,y+sin(t*8)*12);cairo_stroke(c);}
for(int i=0;i<180;i++){double x=i*7.3,y=720-i%5*4,h=22+i%11*4;color(c,.09+i%3*.035,.32+i%4*.035,.16);cairo_set_line_width(c,3);cairo_move_to(c,x,y);cairo_curve_to(c,x,y-h*.4,x+sin(t*2+i)*12,y-h*.8,x+sin(t*2+i)*18,y-h);cairo_stroke(c);}
cairo_restore(c);cairo_surface_flush(s);auto*d=cairo_image_surface_get_data(s);for(int y=0;y<1080;y++)if(fwrite(d+y*cairo_image_surface_get_stride(s),4,1920,stdout)!=1920)return 1;}
cairo_destroy(c);cairo_surface_destroy(s);return 0;}
