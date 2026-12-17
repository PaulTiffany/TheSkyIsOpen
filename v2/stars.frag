#version 330
in vec3 tint;
in float bright;
out vec4 color;
void main(){
 vec2 p=gl_PointCoord-.5;
 float d=dot(p,p);
 float s=exp(-d*113.)+.08*exp(-d*19.);
 s+=smoothstep(1.,4.,bright)*.32*exp(-abs(p.x*p.y)*380.-d*16.);
 color=vec4(s*tint,1.);
}
