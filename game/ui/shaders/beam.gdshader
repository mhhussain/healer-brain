shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled;
// A beam of light through mist: bright at the lamp, gone at its end, soft at its sides.
uniform vec4 tone : source_color = vec4(1.0, 0.86, 0.56, 1.0);
uniform float strength = 0.4;

void fragment() {
	float along = 1.0 - UV.y;
	float side = pow(abs(dot(normalize(NORMAL), normalize(VIEW))), 1.6);
	ALBEDO = tone.rgb;
	ALPHA = strength * pow(along, 1.8) * side;
}
