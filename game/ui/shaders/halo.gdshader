shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// The glow round a lamp, always turned to the viewer.
uniform vec4 tone : source_color = vec4(1.0, 0.68, 0.3, 1.0);
varying float beat;

void vertex() {
	beat = 0.9 + 0.1 * sin(TIME * 5.0 + MODEL_MATRIX[3].x * 7.0) * sin(TIME * 3.1 + MODEL_MATRIX[3].z);
	float k = length(MODEL_MATRIX[0].xyz);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * k, INV_VIEW_MATRIX[1] * k, INV_VIEW_MATRIX[2] * k, MODEL_MATRIX[3]);
}

void fragment() {
	float r = length(UV - 0.5) * 2.0;
	ALBEDO = tone.rgb;
	ALPHA = (pow(clamp(1.0 - r, 0.0, 1.0), 2.4) * 0.75 + pow(clamp(1.0 - r * 3.0, 0.0, 1.0), 2.0) * 0.6) * beat;
}
