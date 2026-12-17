#version 330
uniform sampler2D plate,scene;
uniform float t,blend,flash,fade,contrast,grain,shadow,bass;
uniform vec4 crop;
uniform int look;
in vec2 uv;
out vec4 color;
#define S smoothstep
void main(){
 vec2 p=(uv-.5)*vec2(1.77778,1.);
 vec2 q=(uv-.5)*crop.zw+crop.xy;
 vec3 a=texture(plate,q).rgb;
 vec3 b=texture(scene,uv).rgb;
 b=1.-exp(-max(b,vec3(0.))*1.4);
 b=pow(b,vec3(.81));
 if(look==1 || look==7 || look==8){
  float l=dot(a,vec3(.23,.67,.1));
  a=mix(vec3(.015,.04,.068),vec3(1.,.94,.77),l)+.15*(a-l);
  if(look==1)a*=1.-.94*S(.37,.72,uv.x);
  if(look==8)a=mix(a,vec3(.014,.035,.055),S(.98,1.,q.x));
 }
 if(look==10){
  float l=dot(a,vec3(.23,.67,.1));
  a=mix(vec3(.014,.03,.047)+l*vec3(.99,.96,.89),a,.45);
 }
 if(look==2){
  float r=length(p);
  a=mix(a,b,(1.-S(.0,.39,r))*S(47.,50.,t));
 }
 if(look==3)a+=b*(1.-S(.21,.66,q.y))*1.05;
 if(look==4){
  float u=length((q-vec2(.495,.48))*vec2(1.7778,1.));
  a+=b*(1.-S(.21,.31,u))*.75*(1.-S(227.23,228.7,t));
 }
 if(t>=230.46&&t<234.7){
  a+=vec3(1.,.46,.17)*.045*exp(-length(p-vec2(-.6,.53))*2.)*(1.+.34*sin(t*10.)+.25*sin(t*17.));
 }
 if(t>=238.69&&t<244.5){
  a+=vec3(.16,.51,.94)*.12*exp(-length(p-vec2(.16,.135))*5.)*(1.+.38*sin(t*4.));
 }
 if(look==5)a+=b*.42;
 if(look==6)a*=1.-.85*S(.51,.98,uv.x);
 vec3 c=mix(b,a*contrast,blend);
 if(look==11){
  // Identical fields at two phases. Hold the right side until "see".
  float split=S(122.62,123.26,t);
  float offset=.25*(1.-split);
  vec2 local=vec2(uv.x+.129-offset-(uv.x>.5+offset?.5:0.),uv.y+.063);
  vec3 field=texture(scene,vec2(abs(local.x),local.y)).rgb;
  vec2 d=(local-vec2(.3785,.437))*vec2(1.77778,1.);
  float r=length(d);
  bool second=uv.x>.5+offset;
  if(second)field+=vec3(1.,.86,.64)*(.024/(.014+r)+1.8*exp(-9.*r)+.66*exp(-abs(d.y)*190.-abs(d.x)*5.)+.60*exp(-abs(d.x)*190.-abs(d.y)*5.));
  c=pow(1.-exp(-max(field,vec3(0.))*1.4),vec3(.81));
  c*=1.-S(.483,.5,abs(uv.y-.5));
  if(second)c*=S(123.25,123.52,t);
  c+=vec3(.62,.8,.94)*(1.-S(.0003,.001,abs(uv.x-.5-offset)))*split*S(.16,.21,uv.y)*(1.-S(.78,.92,uv.y));
 }
 c*=1.-.87*shadow*(1.-S(.11,.40,uv.y))*(1.-S(.18,.62,uv.x));
 float v=dot(p,p);
 c*=1.-.26*v;
 c+=vec3(1.,.75,.49)*flash*exp(-v*2.5);
 float n=fract(52.982*fract(dot(gl_FragCoord.xy+fract(t)*151.,vec2(.06711,.005837))));
 color=vec4((c+(n-.5)*grain)*fade,1.);
}
