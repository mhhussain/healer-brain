// How the solid things of Tollhaven are drawn: see town.gdshader. With SEE_THROUGH set, what stands
// between the camera and the hero turns to dots.

#include "light.gdshaderinc"
#ifdef SEE_THROUGH
#include "../see_through.gdshaderinc"
#endif

uniform sampler2DArray surfaces : source_color, filter_linear_mipmap, repeat_enable;

varying vec3 at;
varying vec3 normal;
varying flat float layer;
varying float glow;

void vertex() {
	float loose = 1.0 - COLOR.a;
	if (loose > 0.01) {
		float w = TIME * 1.5 + VERTEX.x * 0.8 + VERTEX.z * 0.6;
		VERTEX += vec3(sin(w), sin(w * 1.7) * 0.25, cos(w * 0.8)) * 0.13 * loose;
	}
	at = VERTEX;
	normal = NORMAL;
	layer = floor(UV2.x + 0.5);
	glow = UV2.y;
}

void fragment() {
#ifdef SEE_THROUGH
	if (in_the_way(at, CAMERA_POSITION_WORLD, FRAGCOORD.xy)) {
		discard;
	}
#endif
	vec3 tex = pow(texture(surfaces, vec3(UV, layer)).rgb * 5.4, vec3(0.8));
	vec3 own = COLOR.rgb * COLOR.rgb;
	vec3 n = normalize(normal);
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - at);
	vec4 g = ground_at(at.xz + n.xz * 0.9);
	// lamps hang at about two metres: their light fades above that
	float pool = g.r * mix(1.0, 0.25, smoothstep(2.4, 5.5, at.y)) * (0.75 + 0.35 * max(n.y, 0.0));
	vec3 c = own * tex * 1.75;
	// weed and salt where the tide stood
	if (at.y < 1.6) {
		float tide = 1.0 - smoothstep(-0.2, 1.0, at.y + (textureLod(noise, at.xz * 0.21 + at.y * 0.3, 0.0).g - 0.5) * 1.1);
		c = mix(c, c * vec3(0.55, 0.78, 0.62), tide * 0.55);
	}
	vec3 lit = c * light_on(at, n, to_eye, 0.0, pool);
	// bright things are held back, so that nothing outshines the lamps and the figures
	lit = lit / (1.0 + lit * 0.9);
	// a wet edge against the moon
	float rim = pow(1.0 - max(dot(n, to_eye), 0.0), 3.0);
	lit += moon * rim * 0.035 * power.x * max(n.y + 0.4, 0.0);
	float shine = pow(max(dot(reflect(-to_eye, n), moon_dir), 0.0), 10.0);
	lit += moon * shine * 0.05 * tex.g;
	lit = mix(lit, own * vec3(1.25, 1.05, 1.2) * (0.8 + 0.5 * tex.r) * lamps_flicker(at.xz * 3.0), glow);
	// beyond the quays the fog closes in, thickest on the water
	float out_there = 1.0 - g.b;
	float low = 1.0 - smoothstep(-1.2, 5.0, at.y);
	if (out_there > 0.0) {
		lit = mix(lit, fog, clamp(out_there * (0.10 + 0.62 * low * (0.25 + mist(at.xz))) * power.w, 0.0, 0.85) * (1.0 - glow * 0.7));
	}
	ALBEDO = in_the_dark(lit);
}
