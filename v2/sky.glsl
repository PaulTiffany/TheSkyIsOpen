#version 330
in vec2 uv;
out vec4 color;
uniform sampler3D noise3;
uniform sampler2D plate,day,night,clouds;
uniform vec4 crop;
uniform float t,bass,travel,roll;
uniform int mode;
#define S smoothstep
#define V vec3
#define U vec2
#define PI 3.14159265
mat2 R(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float N(V p){return textureLod(noise3,p/128.,0.).x;}
float F(V p){
 float s=0.,a=.53;
 for(int i=0;i<7;i++){s+=N(p)*a;p=p.yzx*2.093+4.;a*=.51;}
 return s;
}
V cold=V(.25,.66,1.),warm=V(1.,.49,.16),milk=V(1.,.87,.69),base=V(.006,.012,.033);
float sq(float x){return x*x;}
V flare(U p,float l,V tint){
 float r=length(p);
 return tint*l*(.003/(.002+r)+.38*exp(-r*14.)+.75*exp(-r*90.)+
 .03*exp(-abs(p.y)*240.-abs(p.x)*4.)+.10*exp(-sqrt(abs(p.x*p.y))*54.));
}
// Camera travels through irregular layers of highly folded, dusty gas
V cloud(U p){
 p=R(-roll)*p;
 V dir=normalize(V(p,1.12));
 V eye=V(.45*sin(travel*.6),.24*cos(travel*.55),travel);
 V L=V(.35*cos(travel*.38),.24*sin(travel*.45),1.);
 float halo=length(p-L.xy);
 V c=base+.56*cold*exp(-halo*4.);
 float jit=fract(52.982*fract(dot(gl_FragCoord.xy,U(.06711,.005837))));
 for(int i=0;i<28;i++){
  float z=6.2-(float(i)+jit)*.21;
  V pos=eye+z*dir;
  V q=pos*V(1.4,2.1,1.2);
  float wave=N(q*.61)+.52*N(q*1.04);
  q.y+=wave*1.6;
  float density=F(q*1.31)+.115*(N(q*23.)-.5);
  float d=density+.11*wave-.035*abs(pos.y)-.5;
  float emit=exp(-abs(d-.073)*28.);
  float a=S(.0,.24,d)*.58*S(.35,1.5,z);
  float dust=S(.108,.24,d);
  V tint=mix(V(.045,.21,.52),V(.23,.77,1.),S(.39,.83,wave));
  tint=mix(tint,V(1.18,.43,.12),S(.72,.99,wave));
  V gas=tint*(.4+emit*1.7)*(1.-.91*dust);
  c=mix(c,gas,a);
 }
 c+=flare(p-L.xy,.9+bass*.28,milk);
 return c*c*1.4+c*.23+base;
}
V galaxy(U p){
 float a=S(76.981,87.953,t)-.965*S(90.695,99.6,t);
 float u=t-77.;
 U r=R(.26-.034*u)*p;
 float pitch=.09+.79*a;
 float dist=1.25+3.6*a-1.14*S(93.438,98.922,t);
 V ro=V(0.,-sin(pitch),-cos(pitch))*dist;
 V rd=normalize(V(r,1.03));
 rd.yz=R(-pitch)*rd.yz;
 V c=base;
 float z0=-ro.y/max(.004,rd.y);
 for(int i=0;i<15;i++){
  float y=(7.-float(i))*.026;
  V q=ro+rd*(z0+y/max(.004,rd.y));
  float d=length(q.xz);
  U v=R(.085*u+3.75*log(.38+d))*q.xz;
  float f=F(V(v*5.,y*7.)+4.)+.36*(F(q*29.)-.49);
  float arm=.5+.5*cos(atan(v.y,v.x)*2.+f*4.+1.6);
  float den=exp(-d*.93-abs(y)*16.)*pow(f*1.75,3.)*(.1+1.5*arm*arm);
  V tint=mix(V(.10,.34,1.),V(1.24,.53,.28),S(.48,.74,f)+.6*exp(-d*3.));
  c+=tint*den*.25;
  c*=1.-.58*S(.54,.77,f)*arm*exp(-abs(y)*28.-d*.48);
 }
 float h=length(r*U(1.,1.5));
 return c+flare(r,.94,milk)+V(1.2,.62,.3)*exp(-h*dist*3.)+cold*.06*exp(-h*3.);
}
V eclipse(U p){
 float zoom=S(194.92,198.12,t),open=S(199.60,200.26,t);
 float rad=.024+.225*zoom+.03*sin(.39*(t-200.)) * zoom;
 U d=p-U(.17,-.08)*(1.-zoom);
 float r=length(d),v=r/rad;
 U n=normalize(d);
 float rays=F(V(n*9.,v*.4+t*.08))+.33*F(V(n*107.,v+t*.08));
 float f=F(V(d*27.,t*.22));
 V c=base+V(.14,.08,.13)*pow(F(V(p*3.,t*.15)),2.);
 V sun=V(1.,.52,.18)*(.54+.95*f)*(.4+.6*sqrt(max(0.,1.-v*v)));
 c+=sun*(1.-S(.998,1.004,v))*2.;
 float coro=pow(max(0.,rays),3.)*(1.8*exp(-abs(v-1.)*3.)+.45*exp(-abs(v-1.)*.85));
 c+=mix(warm,milk,rays*.7)*(coro+1.4*exp(-abs(v-1.)*65.));
 float occ=length(d-U((1.-S(195.3,199.035,t))*1.2-.07*open,.004*sin(t*.65)))-rad*1.009;
 c=mix(base*.32,c,S(-.001,.001,occ));
 c+=flare(d-U(rad,0.),open*2.3,milk);
 return c+flare(d,1.8*(1.-zoom),warm);
}
V globe(U p){
 float a=S(211.23,219.43,t)-.43*S(221.55,223.72,t)+.43*S(224.36,226.46,t),b=S(224.36,227.1,t);
 float radius=.245+.55*a+1.6*b;
 U xy=R(-.32+.054*(t-211.2))*(p-U(.15-.27*a,.08+.75*a+.91*b))/radius;
 float r=length(xy);
 V n=V(xy,sqrt(max(0.,1.-r*r)));
 V l=normalize(V(-.73,-.68,-.52+.88*a));
 float lit=dot(n,l);
 V v=n;v.yz=R(.23)*v.yz;v.xz=R(-1.45+.053*(t-211.))*v.xz;
 U co=U(atan(v.x,v.z)/(2.*PI),asin(clamp(v.y,-1.,1.))/PI)+.5;
 V land=texture(day,co).rgb;
 float fog=texture(clouds,co+U(.0004*t,0.)).r;
 fog=clamp(fog*1.62+.28*(F(n*24.)-.4),0.,1.);
 V c=mix(land*land*1.45+V(.009,.055,.14),V(1.),sq(fog)*1.1)*(.025+1.6*max(0.,lit));
 c+=texture(night,co).rgb*V(2.45,1.6,.63)*(1.-S(-.27,.04,lit));
 c+=cold*( .21+.9*S(-.35,.6,lit))*pow(1.-n.z,3.);
 c=mix(c,base,S(.999,1.002,r));
 c+=cold*exp(-abs(r-1.)*55.)*(.1+1.3*S(-.5,.75,lit));
 c+=flare(xy+U(.735,.69),2.2*exp(-(t-211.2)*.53),milk);
 return c;
}
// Camera sweeping over a ring plane. The oblique rays meet the globe
// and rings at different distances, including the planet's cast shadow.
V rings(U p){
 float l=S(183.949,189.434,t),u=S(189.434,194.920,t);
 float tilt=.42-.26*l+.27*u;
 float bank=.34-.54*l-.29*u;
 float size=.177+.184*l+.44*u;
 U center=U(-.20+.24*l+1.11*u,.065-.10*l+.23*u);
 U q=R(bank)*(p-center)/size;
 V ray=V(0.,0.,1.);
 V O=V(q,-5.);
 V light=normalize(V(-.81,-.35,-.23+.64*l-.5*u));
 V pole=V(0.,cos(tilt),sin(tilt));
 float r=length(q),top=5.-sqrt(max(0.,1.-r*r));
 V normal=O+ray*top;
 float facing=dot(normal,light);
 V c=base+V(.046,.066,.15)*pow(F(V(p*3.,.3)),2.);
 if(r<1.){
  float latitude=dot(normal,pole);
  float w=latitude+.025*(F(normal*9.+t*.05)-.5);
  float strand=F(V(13.*w,29.*w,1.8))+ .12*N(V(166.*w,0.,0.));
  V bands=mix(V(.13,.25,.41),V(1.21,.79,.44),S(.34,.76,strand));
  float ringHit=-latitude/dot(pole,light);
  float sr=length(normal+light*ringHit);
  float sh=ringHit>0. && sr>1.38 && sr<2.7?.26:1.;
  c=base+bands*(.022+1.35*max(0.,facing)*sh);
  c+=cold*pow(1.+normal.z,3.)*(.12+.68*S(-.7,.35,facing));
 }
 float d=-dot(O,pole)/dot(ray,pole);
 V pos=O+d*ray;
 float h=length(pos);
 if(h>1.37 && h<2.71 && (r>1. || d<top)){
  float smoothGap=S(1.37,1.54,h)*(1.-S(2.56,2.71,h))*(.13+.87*S(.042,.057,abs(h-2.22)));
  float rings=.35+.42*N(V(h*44.,1.,.5))+.21*N(V(h*177.,.5,.5))+.18*sin(h*520.);
  float occ=length(cross(pos,light));
  float shadow=dot(pos,light)<0.?S(.97,1.03,occ):1.;
  V col=mix(V(.25,.44,.69),V(1.24,.85,.57),S(1.42,2.25,h));
  c=mix(c,col*(.025+shadow*rings)*(1.-.65*S(2.25,2.7,h)),smoothGap*.94);
 }
 c+=V(.13,.53,1.)*exp(-abs(r-1.)*60.)*S(-.33,.43,facing);
 return c+flare(p-U(-.61+.78*u,-.21+.13*u),.74+.14*bass+.6*u,milk);
}
V starlight(U p){
 float a=S(200.24,204.762,t),b=S(204.762,211.23,t);
 U d=p-U(.19*sin(a*4.8),-.13*sin(a*3.14))*(1.-b);
 float r=length(d);
 float dust=F(V(d*4.,t*.19));
 V c=base+V(.10,.14,.39)*dust*dust;
 c+=mix(V(.23,.52,1.),V(1.,.55,.28),a)*exp(-r*(11.-6.*a))*(.28+.26*dust)*(1.-.87*b);
 return c+flare(p,.14+.92*S(210.47,211.23,t),milk);
}
void main(){
 U p=(uv-.5)*U(1.777778,1.);
 V c=base;
 if(mode==10)c=rings(p);
 if(mode==11)c=starlight(p);
 if(mode==1)c=cloud(p);
 if(mode==2)c=galaxy(p);
 if(mode==3)c=eclipse(p);
 if(mode==4)c=globe(p);
 if(mode==5){
  U x=p+U(.23,.022);float radius=.355;
  float q=length(x)/radius;
  V n=V(x/radius,sqrt(max(0.,1.-q*q)));
  float f=F(n*7.+V(0.,0.,t*.08))+.42*F(n*43.);
  c+=mix(warm*.43,milk*1.38,f)*(.34+.76*n.z)*(1.-S(.997,1.002,q));
  c+=warm*(.34*exp(-abs(q-1.)*7.)+.35*exp(-abs(q-1.)*67.));
  float z=length(x-U((t-111.)*.372,.055));
  c=mix(base*.29,c,S(.050,.052,z));
 }
 if(mode==6 || mode==7){
  float x=t-114.008;
  float u=length(U(x*.58,.22));
  float mag=(u*u+2.)/(u*sqrt(u*u+4.));
  float l=mode==6?mag:t<126.16?.22:1.+.8*sin((t-120.19)*2.44);
  c+=flare(p+U(.216,.063),l*1.6,milk);
  c+=cold*.18*pow(F(V(p*2.,.5)),3.);
 }
 if(mode==8)c+=V(.018,.11,.19)*exp(-length(p-U(-.43,.15))*2.);
 color=vec4(c,1.);
}
