shader_type spatial;
render_mode unshaded, world_vertex_coords;

// The ground underfoot: two painted surfaces, one showing through the other in patches, with
// silt in the corners, puddles that hold the sky and the lamps, and rain-drips on the puddles.
// It is kept darker and plainer than what stands on it, so that figures and warnings read.

#include "light.gdshaderinc"

uniform sampler2DArray surfaces : source_color, filter_linear_mipmap, repeat_enable;
uniform int layer_a;
uniform int layer_b;
uniform vec3 tint_a : source_color;
uniform vec3 tint_b : source_color;
uniform float size_a = 3.2; // metres a tile covers
uniform float size_b = 4.0;
uniform float turn_a = 0.0; // 1 lays its boards north and south
uniform float slide_a = 0.0; // how far each row of tiles is slid past the last, for what is laid in courses
uniform float patches = 0.4; // how much of the second shows
uniform float wet = 0.5; // how much of it is puddle
uniform float gloss = 0.35; // how wet the rest looks

varying vec3 at;

void vertex() {
	at = VERTEX;
}

float ring(vec2 p, float t) {
	vec2 cell = floor(p);
	vec2 h = fract(sin(vec2(dot(cell, vec2(127.1, 311.7)), dot(cell, vec2(269.5, 183.3)))) * 43758.5);
	float age = fract(t * 0.55 + h.x * 7.0);
	float d = length(fract(p) - 0.3 - h * 0.4);
	return smoothstep(0.05, 0.0, abs(d - age * 0.42)) * (1.0 - age) * step(0.35, h.y);
}

void fragment() {
	vec2 p = at.xz;
	vec4 g = ground_at(p);
	// the shade is read three times over, for a soft edge
	float s = g.g * 0.4 + (ground_at(p + vec2(0.17, 0.05)).g + ground_at(p + vec2(-0.13, 0.13)).g) * 0.3;
	vec4 big = texture(noise, p * 0.021);
	vec4 fine = texture(noise, p * 0.11);
	vec2 ua = turn_a > 0.5 ? p.yx : p;
	ua /= size_a;
	// no two rows of tiles line up, so the eye finds no pattern
	vec3 a = textureGrad(surfaces, vec3(ua.x + floor(ua.y) * slide_a, ua.y, float(layer_a)), dFdx(ua), dFdy(ua)).rgb;
	vec3 b = texture(surfaces, vec3(p / size_b, float(layer_b))).rgb;
	float low = 1.0 - smoothstep(0.10, 0.30, a.g); // the gaps between stones fill first
	float k = smoothstep(0.60, 0.40, big.r + (fine.g - 0.5) * 0.35 + 0.5 - patches - low * 0.12);
	// broad washes of colour, so that no two yards of floor match
	vec3 wash = 1.0 + (vec3(big.g, big.r, big.a) - 0.5) * vec3(0.30, 0.22, 0.26);
	// the painting is calmed down underfoot: half its contrast, none of its colour lost
	vec3 c = mix(sqrt(a * 5.4) * tint_a, sqrt(b * 5.4) * tint_b, k) * wash * 0.62;
	vec2 bent = (vec2(fine.g, big.a) - 0.5) * 0.10 + (vec2(fine.a, fine.b) - 0.5) * 0.035;
	float pool_edge = big.b * 0.25 + texture(noise, p * 0.043 + 0.37 + bent).r + (fine.r - 0.5) * 0.16 + low * 0.10 + (wet - 0.5) * 0.4;
	float puddle = smoothstep(0.85, 0.92, pool_edge);
	c *= mix(1.0, 0.70, smoothstep(0.70, 0.88, pool_edge));
	vec3 lit = c * light_on(vec3(p.x, 0.0, p.y), vec3(0.0, 1.0, 0.0), FROM_ABOVE, s * 0.85, g.r);
	lit += lamp * g.r * g.r * power.z * 0.05;
	lit *= 1.0 - s * 0.22;
	if (puddle > 0.0) {
		// what the wet gives back: the pale sky, and lamps further off
		vec2 wob = (fine.ga - 0.5) * 0.7;
		vec2 up = normalize(-INV_VIEW_MATRIX[2].xz + 0.0001); // away from the camera, along the ground
		float drops = ring(p * 0.9, TIME) + ring(p * 0.9 + 17.3, TIME * 1.13);
		float glint = ground_at(p + up * 1.8 + wob).r * 0.6 + ground_at(p + up * 3.2 + wob * 1.6).r * 0.4;
		float cloud = textureLod(noise, (p + wob * 0.5) * 0.024 + vec2(TIME * 0.003, 0.0), 0.0).r;
		float streaks = textureLod(noise, vec2(dot(p, up) * 0.03, dot(p, vec2(-up.y, up.x)) * 0.35) + wob * 0.05, 1.0).a;
		vec3 mirror = mix(deep * 1.1, sky * 1.25 + moon * 0.30, smoothstep(0.35, 0.80, cloud + (fine.b - 0.3) * 0.18)) * 0.50 * (1.0 - s * 0.5);
		mirror += lamp * glint * glint * power.z * (0.22 + 0.40 * smoothstep(0.30, 0.95, streaks)) + moon * drops * 0.10;
		lit = mix(lit, mirror + lit * 0.22, puddle * 0.9);
		// the bright lip of the water
		lit += (sky * 0.10 + moon * 0.03) * smoothstep(0.0, 0.35, puddle) * smoothstep(1.0, 0.55, puddle) * (1.0 - s * 0.6);
	}
	// a sheen on whatever stands a little proud
	lit += (moon * 0.045 * power.x * (1.0 - s) + lamp * g.r * power.z * 0.10) * smoothstep(0.22, 0.5, a.g) * gloss * (1.0 - puddle) * (0.4 + fine.g);
	// a wisp of mist
	lit = mix(lit, fog, mist(p) * 0.20 * power.w * smoothstep(3.0, 11.0, distance(p, hero.xz)));
	ALBEDO = in_the_dark(lit);
}
