shader_type spatial;
render_mode unshaded, world_vertex_coords;

// The harbour: black water that moves, gives back the moon, the lamps and the walls, and breaks in
// foam along the quays. Mist lies on it, thicker the further from land.

#include "light.gdshaderinc"

varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 p = at.xz;
	// the sea keeps its own colour, whatever quarter it lies against
	vec3 above = mix(sky, vec3(0.045, 0.17, 0.20), 0.55);
	vec3 below = mix(deep, vec3(0.007, 0.030, 0.042), 0.6);
	vec4 a = texture(noise, p * 0.055 + vec2(TIME * 0.010, TIME * 0.006));
	vec4 b = texture(noise, p * 0.090 - vec2(TIME * 0.008, -TIME * 0.011));
	vec4 c = texture(noise, p * 0.23 + vec2(-TIME * 0.02, TIME * 0.013));
	vec2 slope = vec2(a.r - b.g, a.a - b.r) * 0.9 + (c.ga - 0.5) * 0.35;
	vec2 up = normalize(-INV_VIEW_MATRIX[2].xz + 0.0001); // away from the camera, along the ground
	float near = ground_at(p).b;
	// lamps and walls stand upside down in it, a little further up the screen
	vec2 w = slope * 1.6;
	vec4 g1 = ground_at(p + up * 1.6 + w * 0.6);
	float glint = g1.r * 0.45 + ground_at(p + up * 3.6 + w).r * 0.6;
	float wall = smoothstep(0.72, 0.98, g1.b);
	float cloud = texture(noise, p * 0.012 + slope * 0.06 + vec2(TIME * 0.0015, 0.0)).r;
	vec3 body = below * 0.42;
	vec3 mirror = mix(below * 0.55, above * 0.55 + moon * 0.10, smoothstep(0.42, 0.90, cloud));
	vec3 col = mix(body, mirror, 0.62 + slope.x * 0.5);
	col = mix(col, below * 0.22, wall * 0.75);
	// the moon's path, broken into sparks
	float spark = smoothstep(0.62, 0.95, a.r * 0.5 + c.g * 0.55 + slope.y * 0.25) * smoothstep(0.35, 0.8, cloud);
	col += moon * spark * 0.55 * power.x * (1.0 - wall * 0.7);
	// small waves, drawn as a painter would: thin pale strokes that come and go
	float crest = smoothstep(0.045, 0.0, abs(texture(noise, p * vec2(0.10, 0.17) + slope * 0.05 + vec2(TIME * 0.007, -TIME * 0.004)).a - 0.52)) * smoothstep(0.45, 0.75, b.r);
	col += (above * 0.22 + moon * 0.06) * crest * (1.0 - wall * 0.6);
	col += lamp * glint * power.z * (0.55 + slope.x * 0.9) * 0.85;
	col += vec3(1.0, 0.92, 0.70) * beam_on(p) * (0.05 + 0.16 * crest + 0.12 * max(slope.x, 0.0));
	// foam: a ragged line on the stones, and slower ones drawing away from it
	float d = (1.0 - near) * 3.0;
	float edge = smoothstep(0.34, 0.12, d + (c.r - 0.5) * 0.5 + sin(TIME * 0.7 + p.x * 0.4 + p.y * 0.3) * 0.06);
	float swell = smoothstep(0.80, 1.0, sin(d * 5.2 - TIME * 0.8 + a.r * 7.0)) * smoothstep(2.4, 0.2, d) * smoothstep(0.42, 0.7, c.g);
	vec3 foam = (above * 0.9 + moon * 0.55 + lamp * g1.r * power.z * 0.6) * 0.55;
	col = mix(col, foam, clamp(edge * 0.75 + swell * 0.35, 0.0, 0.85));
	float m = mist(p) * (0.35 + 0.65 * smoothstep(0.6, 3.0, d));
	col = mix(col, fog, clamp((0.12 + m * 0.75) * power.w, 0.0, 0.85));
	ALBEDO = in_the_dark(col);
}
