shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, fog_disabled;

// Torchlight where it falls on a wall or a floor: a soft round patch laid flat on it.

varying float beat;
varying float near;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	beat = 0.88 + 0.12 * sin(TIME * 7.0 + o.x * 3.1) * sin(TIME * 4.1 + o.x + o.z);
	near = 1.0 - smoothstep(40.0, 100.0, distance(CAMERA_POSITION_WORLD, o));
}

void fragment() {
	float f = max(1.0 - length(UV * 2.0 - 1.0), 0.0);
	ALBEDO = COLOR.rgb * f * f * (1.6 - 0.6 * f) * beat * near;
}
