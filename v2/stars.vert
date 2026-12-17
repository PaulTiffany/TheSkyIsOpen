#version 330
in vec4 pt;
in vec3 rgb;
uniform float t,travel,roll,H;
uniform int mode;
out vec3 tint;
out float bright;
mat2 R(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
void main(){
 vec3 x=pt.xyz;
 float alpha=1.;
 if(mode==11){
  float a=smoothstep(200.24,204.762,t),b=smoothstep(204.762,211.23,t);
  float dist=4.25-2.09*a-2.48*b;
  x.xz=R(.16*a+1.10*b)*x.xz;
  x.xy=R(.3*a+.22*b)*x.xy;
  x.xy+=vec2(.19*sin(a*4.8),-.13*sin(a*3.14))*(1.-b)*max(0.,dist);
  x.z+=dist;
  alpha=smoothstep(.08,.42,x.z);
 }else if(mode==9){
  float u=clamp((t-145.4)/10.56,0.,1.);
  x.xz=R(-u*.94)*x.xz;
  x.xy=R(.19*u)*x.xy;
  x.z+=.22+6.7*(1.-pow(1.-u,1.65));
  alpha=1.-smoothstep(7.4,11.,x.z);
 }else if(mode==2){
  float u=t-77.,a=smoothstep(76.981,87.953,t)-.965*smoothstep(90.695,99.6,t),pitch=.09+.79*a;
  x.xz=R(-.085*u)*x.xz;
  x.yz=R(pitch)*x.yz;
  x.z+=1.25+3.6*a-1.14*smoothstep(93.438,98.922,t);
  x.xy=R(-.26+.034*u)*x.xy*1.03;
 }else{
  x.z=mod(x.z-travel,7.5);
  if(mode==1)x.xy-=vec2(.45*sin(travel*.6),.24*cos(travel*.55));
  x.xy=R(roll)*x.xy*1.12;
  alpha=smoothstep(0.,.45,x.z)*(1.-smoothstep(6.6,7.5,x.z));
 }
 if(x.z<.045){gl_Position=vec4(4,4,1,1);return;}
 vec2 screen=x.xy/x.z;
 gl_Position=vec4(screen*vec2(1.125,2.),0,1);
 float scale=1.38*pt.w*pow(3.5/x.z,.76);
 float w=clamp(scale,.67,13.);
 gl_PointSize=max(3.,w*5.*H/1080.);
 bright=scale;
 tint=rgb*alpha*min(1.,scale*scale*2.2)*(.87+.13*sin(3.*t+pt.x*88.));
 if(mode==10){
  float l=smoothstep(183.949,189.434,t),u=smoothstep(189.434,194.920,t);
  float tilt=.42-.26*l+.27*u;
  vec2 q=R(.34-.54*l-.29*u)*(screen-vec2(-.20+.24*l+1.11*u,.065-.10*l+.23*u))/(.177+.184*l+.44*u);
  float h=length(q/vec2(1.,sin(tilt)));
  tint*=smoothstep(.997,1.01,length(q))*(1.-.94*smoothstep(1.37,1.54,h)*(1.-smoothstep(2.56,2.71,h)));
 }
 if(mode==3){
  float z=smoothstep(194.92,198.12,t);
  vec2 d=screen-vec2(.17,-.08)*(1.-z);
  tint*=smoothstep(.001,.003,length(d-vec2((1.-smoothstep(195.3,199.035,t))*1.2-.07*smoothstep(199.60,200.26,t),.004*sin(t*.65)))-(.024+.225*z+.03*sin(.39*(t-200.))*z)*1.009);
 }
 if(mode==4){
  float a= smoothstep(211.23,219.43,t)-.43*smoothstep(221.55,223.72,t)+.43*smoothstep(224.36,226.46,t),b=smoothstep(224.36,227.1,t);
  tint*=smoothstep(.0,.01,length(screen-vec2(.15-.27*a,.08+.75*a+.91*b))-(.245+.55*a+1.6*b));
 }
 if(mode==5)tint*=smoothstep(.36,.37,length(screen+vec2(.23,.022)));
}
