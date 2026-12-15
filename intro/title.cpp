// DADFLIX. Original animated title. Positions in a virtual 1920 x 1080 camera.
#include <cstdio>
#include <cmath>
#include <algorithm>
#include <vector>
#include <cstdlib>
#include <cstdint>
using namespace std;
struct rgb{
 float r,g,b;
 rgb operator+(rgb q)const{return {r+q.r,g+q.g,b+q.b};}
 rgb operator*(float f)const{return {r*f,g*f,b*f};}
};
float sq(float v){return v*v;}
float sat(float v){return clamp(v,0.f,1.f);}
float mix(float a,float b,float t){return a+(b-a)*t;}
rgb mix(rgb a,rgb b,float t){return a*(1-t)+b*t;}
float ease(float a,float b,float t){float q=sat((t-a)/(b-a));return q*q*(3-2*q);}
float gl(float d){float x=1+.1f*d*d; x=x*x;return 1/(x*x*x);}
float rand1(unsigned i){i^=i>>16;i*=0x7feb352d;i^=i>>15;i*=0x846ca68b;i^=i>>16;return (i&65535)/65535.f;}
float fbm(float x,float y){
 float s=0,w=.7f;
 for(int k=0;k<4;k++){
  int i=floor(x),j=floor(y);
  float a=ease(0,1,x-i),b=ease(0,1,y-j);
  unsigned m=(i+791*j)+15367;
  s+=w*mix(mix(rand1(m),rand1(m+1),a),mix(rand1(m+791),rand1(m+792),a),b);
  x=x*2.15f+13.3f;y=y*2.04f+.6f;w*=.49f;
 }
 return s;
}
struct glyph{
 int w,stride,h;
 vector<float> a;
 void load(FILE* f){
  fread(&w,4,1,f);stride=(w+60)*3;h=(176+60)*3;int n=h*stride;
  vector<unsigned char> data(n);fread(data.data(),1,n,f);
  a.resize(n,1900);
  for(int j=1;j<h-1;j++)for(int i=1;i<stride-1;i++){
   int k=j*stride+i;
   if((data[k]>0&&data[k]<255)||data[k]!=data[k+1]||data[k]!=data[k-1]||data[k]!=data[k-stride]||data[k]!=data[k+stride]){
     a[k]=abs(data[k]/255.f-.5f);
   }
  }
  for(int dir:{1,-1})for(int y=1;y<h-1;y++)for(int x=1;x<stride-1;x++){
    int k=y*stride+x;if(dir<0)k=n-k-1;
    int v=k-stride*dir;
    a[k]=min({a[k],a[k-dir]+1,a[v]+1,a[v-1]+1.414214f,a[v+1]+1.414214f});
  }
  for(int k=0;k<n;k++)a[k]*=(data[k]<128?1.f:-1.f)/3;
 }
 float d(float x,float y)const{
   float X=x*3+89.5f,Y=y*3+89.5f;
   if(X<0||Y<0||X>=stride-1||Y>=h-1)return 30;
   int u=int(X),v=int(Y),k=v*stride+u;
   return mix(mix(a[k],a[k+1],X-u),mix(a[k+stride],a[k+stride+1],X-u),Y-v);
 }
} glyphs[8];
int W,H;float unit;
vector<rgb> canvas;
vector<unsigned char> pixels,sub;
rgb night[8]={{255,75,86},{255,161,55},{255,194,61},{55,219,168},{101,180,255},{255,113,84},{63,224,200},{255,186,54}};
void light(float x,float y,float a,float b,rgb c,float ang=0){
 float ca=cos(ang),sa=sin(ang);
 int l=max(0,int((x-2.7*(abs(ca*a)+abs(sa*b)))*unit)),r=min(W,int((x+2.7*(abs(ca*a)+abs(sa*b)))*unit)+1);
 int v=max(0,int((y-2.7*(abs(sa*a)+abs(ca*b)))*unit)),w=min(H,int((y+2.7*(abs(sa*a)+abs(ca*b)))*unit)+1);
 for(int j=v;j<w;j++)for(int i=l;i<r;i++){
    float u=(i+.5)/unit-x,t=(j+.5)/unit-y;
    float d=sq((u*ca+t*sa)/a)+sq((t*ca-u*sa)/b);
    if(d<6)canvas[j*W+i]=canvas[j*W+i]+c*max(0.f,gl(sqrt(d))-.0596f);
 }
}
float beat(float x){
 return -6*gl((x+32)/9)+9*gl((x+12)/4)-52*gl((x+2)/4.3f)+24*gl((x-8)/4.5f)-12*gl((x-34)/10);
}
#ifdef DADFLIX_WINTER
#include "winter.h"
#endif
void draw(float t,bool k){
 float end=k?3.2f:5.2f;
 float fade=ease(0,.19f,t)*ease(end-.018f,end-(k?.27f:.40f),t);
 float gather=ease(2.50f,2.95f,t)+.024f*gl((t-2.97f)/.055f);
 float hit=gl((t-2.98f)/.155f),pulse=gl((t-.37f)/.086f)+gl((t-1.11f)/.085f);
 float energy=k?ease(0,1,t):.25f+.45f*ease(0,1.3f,t)+.16f*pulse+.26f*hit;
 float zoom=k?1.26f+.08f*gl(t):1.24f+.23f*gl(t*1.6f)+.065f*gather+.02f*hit-.013f*t;
 float cy=k?505:500+10*(1-gather)+5*hit;
 float x0=960-(796+110*(1-gather))*.5f*zoom;
 if(k)x0=960-796*.5f*zoom;
 float sweep=-450+2400*ease(.08f,1.62f,t)+2200*ease(2.7f,4.52f,t)-2200*ease(1.63f,2.65f,t);
 int cols=241,rows=136;
 vector<rgb> haze(cols*rows);
 for(int j=0;j<rows;j++)for(int i=0;i<cols;i++){
  float u=i*8-960,v=j*8-515;
  float noise=fbm(u*.004f+t*.046f,v*.006f+.0025f*u+t*.048f);
  float shaft=fbm(u*.011f+v*.003f-t*.076f,v*.00055f);
  float vig=sat(1-u*u/1350000-v*v/430000);
  rgb a=k?rgb{12,18,51}:rgb{5,4,8},b=k?rgb{0,52,72}:rgb{54,2.8,4};
  rgb c=a*(.22f+.78f*vig)+b*(energy*vig*gl(v/249)*(.35f+.5f*noise+.15f*shaft));
  c=c+(k?rgb{38,17,51}:rgb{1,6,12})*(gl((v+360)/340)*vig*(.4f+shaft*.6f));
#ifdef DADFLIX_WINTER
  c=sky(u,v+515,t,k,noise,energy);
#endif
  haze[j*cols+i]=c;
 }
 #pragma omp parallel for
 for(int j=0;j<H;j++)for(int i=0;i<W;i++){
  float u=(i+.5f)/(8*unit),v=(j+.5f)/(8*unit);int ix=(int)u,iy=(int)v;
  int p=iy*cols+ix;
  canvas[j*W+i]=mix(mix(haze[p],haze[p+1],u-ix),mix(haze[p+cols],haze[p+cols+1],u-ix),v-iy);
 }
#ifdef DADFLIX_WINTER
 forest(t,k);
 snowfall(t,k,false);
#else
 for(int z=0;z<(k?85:360);z++){
  float a=rand1(781+z),b=rand1(13935+z),c=rand1(3748+z);
  float x=fmod(a*1920+(4+7*b)*t,1920.f),y=fmod(1080+b*1080-(8+15*c)*t,1080.f);
  float size=(k?1.4f:.34f)+((k?3:2)*powf(c,6));
  light(x,y,size,size*(k?1:1.55f),(k?night[z%8]:rgb{245,92,55})*(.06f+rand1(z+50)*.29f)*sq(sin(t*(.4+c)+10*a)),.41f);
 }
#endif
 float x=x0;int seq=0;
 for(int i=0;i<8;i++){
   if(i==1&&k)continue;
   glyph& ch=glyphs[i];
   float cx=x+zoom*ch.w*.5f;
   x+=zoom*(ch.w+12)*(i==1?1-gather:1);
   float appear=k?ease(.07f*seq,.07f*seq+.32f,t):ease(.095f*i,.095f*i+.56f,t);
   float y=cy,angle=0,tilt=1;
   if(k){
     float dt=t-.072f*seq;
     y+=-100*(1-appear)+17*gl((dt-.34f)/.102f)-6*gl((dt-.47f)/.098f);
     angle=(seq%2?1:-1)*.19f*(1-appear)+.018f*gl((dt-.52f)/.14f);
   }else{
    y+=18*(1-appear);
    tilt=.84f+.16f*appear;
    if(i==1){
      float a=max(0.f,t-2.04f);
      angle=.157f*ease(1.81f,2.01f,t)+a*1.54f+a*a*1.7f;
      y+=10*ease(1.81f,2.01f,t)+1560*a*a;
      cx-=13*ease(1.81f,2.01f,t)+a*62;
      tilt=cos(a*3.1f);
      if(t>2.76f)continue;
    }
   }
   seq++;
   float sx=zoom*max(.086f,abs(tilt)),sy=zoom;
   float ca=cos(angle),sa=sin(angle);
   float dx=abs(ca)*sx*(ch.w*.5f+22)+abs(sa)*sy*114;
   float dy=abs(sa)*sx*(ch.w*.5f+22)+abs(ca)*sy*114;
   int x1=max(0,int((cx-dx)*unit)),x2=min(W,int((cx+dx)*unit)),y1=max(0,int((y-dy)*unit)),y2=min(H,int((y+dy)*unit));
   float r=2.2f,shine=(k?.84f:.94f)*appear;
   if(i==1)shine*=1-.56f*ease(1.85f,2.33f,t)+.3f*gl((t-1.83f)/.042f);
   #pragma omp parallel for
   for(int j=y1;j<y2;j++)for(int h=x1;h<x2;h++){
      int p=j*W+h;
      float U=(h+.5f)/unit,V=(j+.5f)/unit;
      float X=(ca*(U-cx)+sa*(V-y))/sx+ch.w*.5f,Y=(ca*(V-y)-sa*(U-cx))/sy+88;
      float d=ch.d(X,Y);
      if(d>20)continue;
      float side=ch.d(X-(960-cx)*.005f,Y-4.1f);
      float bevel=gl((d+.58f)/1.01f);
      float spec=gl((U+.41f*(V-cy)-sweep)/81.f);
      float micro=rand1(uint32_t((int)(X*2)+18381*(int)(Y*2)));
      float gleam=gl((Y-28+.029f*X)/87);
      float f=1-Y/176;
      rgb mat=k?night[i]*(.88f+.19f*f):rgb{182+72*gleam+12*f,11+30*gleam+7*f,22+26*gleam+4*f};
      rgb rim=k?night[i]*.32f:rgb{62,2,11};
      rgb prev=canvas[p]+(k?night[i]:rgb{244,13,16})*(.115f*gl(max(d,0.f)/8)*shine);
      float nx=ch.d(X+.6f,Y)-ch.d(X-.6f,Y),ny=ch.d(X,Y+.6f)-ch.d(X,Y-.6f);
      float li=sat(.40f-.30f*nx-.43f*ny);
      mat=mat*(.984f+.032f*micro)+rgb{39,67,47}*(spec*(.61f+.35f*f));
      mat=mix(mat,mat*.43f+rgb{255,175,144}*(li*(.85f+spec)),bevel);
      mat=mat+rgb{56,53,49}*(spec*gl((Y-3)/12));
      mat=mat*shine;
      prev=mix(prev,rim*(shine*(.5f+1.6f*gl(side/.68f))),sat(.5f-side*unit*min(sx,sy)));
#ifdef DADFLIX_WINTER
      rgb skyBehind=canvas[p];
#endif
      canvas[p]=mix(prev,mat,sat(.5f-d*unit*min(sx,sy)));
#ifdef DADFLIX_WINTER
      canvas[p]=mix(skyBehind,canvas[p],ease(0,.62f,appear));
      if(Y<12 && ny<-.25f && d>-9)
        snowcap(canvas[p],i,X,Y,d,ny,appear,spec,micro,t);
#endif
   }
 }
 if(!k){
   float head=250+885*t;
   float opacity=ease(.01f,.26f,t)*ease(2.42f,1.77f,t);
   if(opacity>0){
    for(int i=0;i<W;i++){
     float u=(i+.5f)/unit;
     float f=opacity*ease(280,480,u)*ease(1640,1420,u)*ease(head+3,head-3,u);
     if(f<=0)continue;
     float b=beat(u-577)+beat(u-1232);
     float pos=681+b*ease(1.57f,1.28f,t);
     float thick=.91f+min(abs(b)*.042f,1.f);
     for(int j=int((pos-36)*unit);j<int((pos+36)*unit);j++){
       float v=(j+.5f)/unit-pos;
       canvas[j*W+i]=canvas[j*W+i]+(rgb{248,34,41}*gl(v/thick)+rgb{103,5,12}*gl(v/7)+rgb{27,1,1}*gl(v/25))*f;
     }
    }
    if(head<1590){
      float py=681+(beat(head-577)+beat(head-1232))*ease(1.57f,1.28f,t);
      light(head,py,36,6,{113,28,21});light(head,py,4,4,{255,242,224});
    }
   }
   for(int i=0;i<110;i++){
      float a=rand1(i*231+1),b=rand1(i*71+2),c=rand1(i+435);
      float dt=t-2.916f-c*.08f;
      if(dt<=0||dt>1)continue;
      float vx=900*(a-.5f),vy=-360*b+85;
      float u=612+vx*dt,v=605+vy*dt+562*dt*dt;
      float f=ease(.85f*c+.25f,0,dt);
      light(u,v,.7f+2.75f*c,.45f+.35f*b,rgb{245,96+66*c,38}*f,atan2(vy+1124*dt,vx));
   }
   if(hit>.001f){light(612,605,470,2.8f,rgb{166,44,37}*hit);light(612,605,68,31,rgb{208,65,41}*hit);light(612,605,13,9,rgb{255,224,195}*hit);}
 }else{
   for(int i=0;i<56;i++){
    float dt=t-.86f-rand1(i+85)*.23f;
    if(dt<0)continue;
    float u=960+(rand1(i+23)-.5f)*(760+dt*800);
    float v=675-dt*(440+220*rand1(i+50))+490*dt*dt;
    if(v<635&&u>412&&u<1510)continue;
    light(u,v,6,2.1,night[i%8]*ease(1.5f,.5f,dt),dt*6+i);
   }
 }
 float brand=k?ease(.72f,1.15f,t):ease(3.045f,3.54f,t);
 if(brand>0){
  int base=int((k?705:686)+(1-brand)*23);
  for(int j=int((base-60)*unit);j<int((base+60)*unit);j++)for(int i=0;i<W;i++){
   float pos=(i+.5f)/unit;
   int row=int(((j+.5f)/unit-base)*2)+120;
   int col=int(pos*2);
   if(row<0||row>=240||col<0||col>=3840)continue;
   float a=sub[row*3840+col]/255.f;
   rgb colr=k?rgb{253,246,227}:rgb{251,230,224};
   canvas[j*W+i]=mix(canvas[j*W+i],colr,a*brand);
  }
 }
#ifdef DADFLIX_WINTER
 snowfall(t,k,true);
#endif
 #pragma omp parallel for
 for(int i=0;i<W*H;i++){
  float n=1.5f*(rand1(i+uint32_t(43892*t))-.5f);
  rgb c=canvas[i];
  pixels[3*i]=clamp((c.r+n)*fade+.5f,0.f,255.f);
  pixels[3*i+1]=clamp((c.g+n)*fade+.5f,0.f,255.f);
  pixels[3*i+2]=clamp((c.b+n)*fade+.5f,0.f,255.f);
 }
}
int main(int argc,char** argv){
 bool kids=atoi(argv[1]);W=atoi(argv[2]);H=W*9/16;unit=W/1920.f;
 canvas.resize(W*H);pixels.resize(W*H*3);sub.resize(3840*240);
 FILE*f=fopen("glyphs.bin","rb");if(!f)return 2;
 for(auto&ch:glyphs)ch.load(f);fclose(f);
 f=fopen(kids?"kids.gray":"slogan.gray","rb");if(!f||fread(sub.data(),1,sub.size(),f)!=sub.size())return 2;fclose(f);
 for(int i=argc==4?atoi(argv[3]):0;i<(argc==4?atoi(argv[3])+1:(kids?80:130));i++){
   draw(i/25.f,kids);if(fwrite(pixels.data(),1,pixels.size(),stdout)!=pixels.size())return 1;
 }
}
