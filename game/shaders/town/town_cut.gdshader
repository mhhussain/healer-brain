shader_type spatial;
render_mode unshaded, world_vertex_coords, cull_disabled;

// The thin things with holes in them: nets, weed and the painted signs, from one picture.

#include "light.gdshaderinc"

uniform sampler2D cutouts : source_color, filter_linear_mipmap, repeat_disable;

varying vec3 at;
varying vec3 normal;
varying flat float which;
varying float glow;

void vertex() {
	float loose = 1.0 - COLOR.a;
	float w = TIME * 1.4 + VERTEX.x * 0.9 + VERTEX.z * 0.7;
	VERTEX += vec3(sin(w), sin(w * 1.7) * 0.2, cos(w * 0.8)) * 0.15 * loose;
	at = VERTEX;
	normal = NORMAL;
	which = floor(UV2.x + 0.5);
	glow = UV2.y;
}

void fragment() {
	vec2 uv = UV;
	vec2 dx = dFdx(UV);
	vec2 dy = dFdy(UV);
	if (which < 0.5) {
		uv = fract(UV) * 0.5;
		dx *= 0.5;
		dy *= 0.5;
	} else if (which < 1.5) {
		uv = vec2(fract(UV.x) * 0.5, 0.5 + clamp(UV.y, 0.0, 0.99) * 0.5);
		dx *= 0.5;
		dy *= 0.5;
	}
	vec4 tex = textureGrad(cutouts, uv, dx * 0.6, dy * 0.6);
	if (tex.a < 0.38) {
		discard;
	}
	vec3 n = normalize(normal);
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - at);
	if (dot(n, to_eye) < 0.0) {
		n = -n;
	}
	vec4 g = ground_at(at.xz + n.xz * 0.6);
	vec3 c = tex.rgb * COLOR.rgb * COLOR.rgb * 1.7;
	float pool = g.r * mix(1.0, 0.25, smoothstep(2.4, 5.5, at.y));
	vec3 lit = c * light_on(at, n, to_eye, 0.0, pool);
	lit = mix(lit, tex.rgb * 1.5, glow);
	lit = mix(lit, fog, clamp((1.0 - g.b) * 0.5 * power.w, 0.0, 0.9));
	ALBEDO = in_the_dark(lit);
}
