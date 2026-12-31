shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled;

// The haze round a lamp: a soft disc that always faces the camera.

uniform float dark;

varying float beat;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz;
	float s = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s, INV_VIEW_MATRIX[2] * s, MODEL_MATRIX[3]);
	beat = 0.86 + 0.14 * sin(TIME * 6.0 + o.x * 3.1 + o.z * 1.7) * sin(TIME * 3.7 + o.x);
}

void fragment() {
	float d = length(UV * 2.0 - 1.0);
	float f = max(1.0 - d, 0.0);
	ALBEDO = COLOR.rgb * (f * f * 0.80 + pow(f, 5.0) * 0.9) * beat * (1.0 - dark * 0.92);
}
