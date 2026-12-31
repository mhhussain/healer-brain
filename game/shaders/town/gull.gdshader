shader_type spatial;
render_mode unshaded, shadows_disabled, cull_disabled;

// Gulls on the wing: each goes round a circle of its own, mostly gliding.

#include "light.gdshaderinc"

varying float under;

void vertex() {
	float seed = INSTANCE_CUSTOM.x;
	float round_by = INSTANCE_CUSTOM.y;
	float a = TIME * INSTANCE_CUSTOM.z + seed * 6.283;
	float beat = smoothstep(0.1, 0.9, sin(TIME * 0.6 + seed * 20.0));
	VERTEX.y += abs(VERTEX.x) * (0.22 + sin(TIME * 7.5 + seed * 9.0) * 0.55 * beat);
	float lean = 0.35;
	VERTEX.xy = mat2(vec2(cos(lean), sin(lean)), vec2(-sin(lean), cos(lean))) * VERTEX.xy;
	mat3 turn = mat3(vec3(cos(a), 0, sin(a)), vec3(0, 1, 0), vec3(-sin(a), 0, cos(a)));
	VERTEX = turn * (VERTEX + vec3(round_by, sin(a * 2.0 + seed) * 0.8, 0.0));
	under = COLOR.r;
}

void fragment() {
	ALBEDO = in_the_dark(mix(sky * 0.5, moon * 0.55 + sky * 0.3, under));
}
