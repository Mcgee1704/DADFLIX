// Winter variation of the DADFLIX ident. Coordinates here use a 1920 × 1080 gate.
// Aurora bands have a crisp lower rim and diffuse vertical rays above the rim.
rgb sky(float u,float y,float t,bool kids,float haze,float energy){
 float edge=sat(abs(u)/940),horizon=gl((y-880+100*edge)/174);
 float em=kids?1.f:.74f+.22f*energy;
 rgb c=mix({4,9,24},{10,27,51},haze*.7f);
 c=c+(kids?rgb{59,40,98}:rgb{24,59,86})*(horizon*(.65f+.45f*haze));
 c=c+(kids?rgb{19,23,60}:rgb{3,15,28})*(gl((y-480)/340)*gl(u/750));
 for(int n=0;n<2;n++){
  float x=u+(y-210)*(.11f-u*.00039f)+t*(n?16:-28);
  float q=x/226+n*3.1f+.24f*sin(t*.68f);
  float py=(n?162:228)+83*sin(q)+28*sin(q*2.35f+t*.32f)+53*edge;
  float ray=fbm(x*.017f+q*.5f,t*.137f+n*32);
  float dy=(py-y+17*ray)/146;
  float curtain=ease(-.47f,.12f,dy)*expf(-abs(dy)*1.31f);
  float rim=gl(dy*11)*.19f;
  float amp=(curtain+rim)*(.26f+.86f*ray)*(.71f+.29f*sin(q+2.2f))*em;
  rgb polar=n?(kids?rgb{149,60,205}:rgb{45,73,170}):rgb{17,180,158};
  c=c+polar*amp;
 }
 return c*(1-.33f*sq(u/995)-.15f*sq((y-520)/580));
}

// A distant mountain range and three ranks of firs. Generate once at master
// resolution and pan each depth at a different speed, with subpixel sampling.
struct Ridge {
 vector<float> top;
 void make(int z){
  top.resize(4100);
  for(int p=0;p<int(top.size());p++){
   float x=p*.5f-1024;
   top[p]=877+z*70-150*sq(x/960)+67*(fbm(.004f*x,z*8.531f)-.6f)
          +22*sin(x/128+3.8f*z)+8*(fbm(.035f*x,z*4.023f)-.5f);
  }
  if(!z)return;
  auto ground=top;
  for(int i=0;i<470/z;i++){
   unsigned seed=15157*z+i*601;
   int p=int(rand1(seed)*4099);
   float side=sq((p-2048)/2048.f);
   float h=(12+z*11+z*z*24*side)*(.28f+.94f*rand1(seed+1));
   float width=h*(.12f+.12f*rand1(seed+2));
   for(int a=-int(2*width);a<=int(2*width);a++){
    if(p+a<0 || p+a>=int(top.size()))continue;
    int j=p+a;
    float f=abs(a)*.5f/width,best=h;
    for(int branch=0;branch<10;branch++){
     float b=branch*.092f;
     if(f>(.12f+b)*(.85f+.31f*rand1(seed+branch+3+(a<0?10:0))))continue;
     best=min(best,h*(b*.77f+f*.23f));
    }
    top[j]=min(top[j],ground[p]-h+best+rand1(seed+200+j)*min(h*.036f,4.f));
   }
  }
 }
};
void forest(float t,bool k){
 static Ridge wood[4];
 for(int z=0;z<4;z++){
  if(wood[z].top.empty())wood[z].make(z);
  const auto& ridge=wood[z].top;
  rgb palette[]={{26,55,85},{15,37,62},{8,22,44},{3,11,25}};
  rgb shade=palette[z]+(k?rgb{17,2,23}:rgb{0,0,0})*(1-.27f*z);
  #pragma omp parallel for
  for(int i=0;i<W;i++){
   float x=(i+.5f)/unit,p=2*(x+64+(t-2.6f)*(.45f+z*z*.42f));
   int a=int(p);
   float y=mix(ridge[a],ridge[a+1],p-a);
   float lightness=.76f+.24f*gl((x-960)/587);
   for(int j=max(0,int(y*unit)-1);j<H;j++){
    float d=(j+.5f)/unit-y;
    float mist=z?0:.24f*gl(d/15);
    rgb c=shade*lightness+rgb{90,120,140}*mist;
    canvas[j*W+i]=mix(canvas[j*W+i],c,sat(.5f+unit*d));
   }
  }
 }
}
void snowcap(rgb& pixel,int i,float x,float y,float d,float ny,float appear,float spec,float micro,float t){
 float h=5.1f+2.3f*sin(x*.085f+3*i)+1.2f*sin(x*.16f+2*i)+.6f*sin(.33f*x+2*i);
 float lip=2.f+2.3f*sq(sin(x*.119f+i))+.35f*sin(.32f*x);
 float mask=ease(h+.6f,h-.5f,d)*ease(-lip-1,-lip,d)*ease(-.25f,-.89f,ny)*ease(11,4,y);
 if(i==1)mask*=1-ease(1.86f,2.1f,t);
 float height=sat((d+lip)/(h+lip));
 rgb ice=mix({98,153,206},{231,251,255},ease(0,.63f,height));
 pixel=mix(pixel,ice*(.95f+.06f*micro+.21f*spec),mask*appear);
}
void crystal(float x,float y,float r,float theta,rgb c){
 light(x,y,r*.89f,r*.89f,c*.165f);
 for(int j=0;j<6;j++){
  float a=theta+j*1.04719755f,u=cos(a),v=sin(a);
  light(x+.52f*r*u,y+.52f*r*v,r*.47f,r*.044f,c*.84f,a);
  for(float sign:{-1.f,1.f}){
   float b=a+sign*.94f;
   light(x+.56f*r*u+.14f*r*cos(b),y+.56f*r*v+.14f*r*sin(b),r*.17f,r*.034f,c*.76f,b);
  }
 }
}
void snowfall(float t,bool kids,bool front){
 const rgb ice={187,231,255};
 for(int i=front?700:0;i<(front?745:700);i++){
  float a=rand1(3031+i),b=rand1(4304+i),z=rand1(93839+i),phase=rand1(2733+i)*6.28f;
  float speed=front?164+91*z:14+67*z;
  float x=fmodf(a*2160+speed*(t*.30f+.31f*sin(phase+t*1.45f))+2160,2160)-120;
  float y=fmodf(b*1230+speed*t,1230)-75;
  float r=front?4+14*sq(z):.43f+1.79f*sq(z);
  float alpha=(front?.095f+.21f*sq(1-z):.10f+.39f*sq(z))*(.61f+.39f*sq(sin(phase+t)));
  if(front)alpha*=1-.95f*ease(790,480,abs(x-960))*ease(315,120,abs(y-533));
  light(x,y,r,r*1.13f,ice*alpha,-.31f);
 }
 if(!front){
  for(int i=0;i<9;i++){
   float a=rand1(i*317+301),b=rand1(i*275+65);
   float x=57+280*a+18*t+33*sin(t+5*b);
   if(i%2)x=1920-x;
   float y=fmodf(131*i+73+(29+36*b)*t,1180)-50;
   float r=(kids?17:10)+15*a;
   crystal(x,y,r,b*8+t*(a-.6f),ice*((kids?.51f:.31f)*(.68f+.32f*cos(i+t))));
  }
  return;
 }
 // Loose powder rolls off the tilted E and flies out on the closing chord.
 for(int i=0;i<162;i++){
  float a=rand1(961+i),b=rand1(589+i),z=rand1(8521+i);
  bool shed=!kids && i<52;
  float dt=t-(kids?.875f:(shed?1.908f:2.954f))-.105f*z;
  if(dt<=0 || dt>1.17f)continue;
  float x=kids?960+(a-.5f)*(920+712*dt):shed?541+(a-.5f)*105+(130*a-14)*dt:612+(a-.5f)*864*dt;
  float y=(kids?633:shed?411:602)-(shed?22:212)*b*dt+dt*dt*(360+152*a);
  float radius=1.1f+z*2.35f;
  float alpha=ease(0,.048f,dt)*ease(.93f+.20f*b,.11f,dt)*(.20f+.61f*b);
  if(kids)alpha*=ease(125,261,abs(x-960));
  light(x,y,radius,radius,ice*alpha);
 }
}
