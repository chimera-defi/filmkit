// The lantern's light builds the world it runs through: sky, ridges, mist, then a lake it touches.
uniform vec2 uC;        // lantern position, frame units (height = 1), origin at frame centre
uniform float uR;       // radius of the lit world around the lantern
uniform float uTouch;   // seconds since the lantern touched the water; negative before
void mainImage(out vec4 c, in vec2 xy) {
    vec2 p = (xy - 0.5*uResolution) / uResolution.y;
    float radius = length(p - uC), reveal = 1.0-smoothstep(uR-0.06, uR, radius);
    vec3 col = vec3(0.001, 0.002, 0.004), warm = vec3(1.0, 0.55, 0.19);
    if (reveal > 0.0) {
        vec3 rd = normalize(vec3(p.x, max(p.y+0.12, 0.015), 0.8));
        vec3 sky = atmosphereSky(rd, normalize(vec3(-0.4, 0.035, 0.8)), 0.1, 24.0);
        sky = pow(max(sky, vec3(0.0)), vec3(0.4545)) + vec3(0.04, 0.025, 0.06);
        col = sky;
        for (int i=0; i<3; i++) {
            float layer = float(i), h = 0.04+0.16*pow(abs(p.x)*2.0,0.7)-0.055*layer;
            h += 0.16*erodedFbm(vec2(p.x*4.0+layer*7.0, 1.7+layer), 4);
            if (p.y < h) col = mix(vec3(0.025,0.045,0.07), sky, 0.4-0.12*layer);
        }
        float fog = heightFog(vec3(0.0,1.3,0.0), normalize(vec3(p,1.0)), 4.0, 0.12, 1.0);
        col = mix(col, vec3(0.37,0.29,0.32), fog*exp(-60.0*pow(p.y+0.065,2.0)));
        if (p.y < -0.10) {
            vec4 wave = waterWaveD(vec2(p.x*12.0,1.0/max(-p.y,0.02)), uTime, vec2(0.8,0.3), 1.5, 0.06, 3.0, 0.01);
            float ring = 0.0;
            if (uTouch >= 0.0) {                       // rings spread from the touch point, then fade
                float d = length(vec2(p.x-uC.x, (p.y+0.20)*3.2));
                ring = sin(d*60.0 - uTouch*14.0)*exp(-uTouch*0.6)*exp(-d*3.0);
            }
            float fr = fresnelDielectric(clamp(-p.y*1.5+wave.y+0.10*ring,0.05,1.0), 1.0, 1.333);
            float above = clamp((uC.y+0.20)*3.0, 0.0, 1.0);          // the reflection tightens as it nears the water
            float streak = pow(max(0.0,1.0-abs(p.x-uC.x)*(9.0+30.0*(1.0-above))),4.0);
            col = mix(vec3(0.025,0.065,0.09), sky, fr) + warm*(0.10+0.20*(1.0-above))*streak*(0.5+0.5*wave.x/0.06) + warm*0.35*max(ring,0.0)*exp(-abs(p.y+0.20)*5.0);
        }
        col *= mix(vec3(0.8,0.85,1.0), warm*1.8, 0.40*exp(-radius*3.0));
    }
    c = vec4(mix(vec3(0.001,0.002,0.004),col,reveal)+warm*0.14*exp(-radius*65.0),1.0);
}
