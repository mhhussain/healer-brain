shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
// A bank of sea mist, drifting.
uniform sampler2D cloud : repeat_enable, filter_linear_mipmap;
uniform vec4 tone : source_color = vec4(0.34, 0.55, 0.6, 1.0);
uniform float strength = 0.35;
uniform float pace = 1.0;

void fragment() {
	float a = texture(cloud, UV * vec2(1.6, 0.5) + vec2(TIME * 0.006 * pace, 0.0)).r;
	float b = texture(cloud, UV * vec2(3.1, 0.9) - vec2(TIME * 0.004 * pace, 0.1)).r;
	float edge = smoothstep(0.0, 0.25, UV.x) * smoothstep(1.0, 0.75, UV.x) * smoothstep(0.0, 0.55, UV.y) * smoothstep(1.0, 0.8, UV.y);
	ALBEDO = tone.rgb;
	ALPHA = clamp((a * 0.7 + b * 0.5 - 0.35) * 1.6, 0.0, 1.0) * edge * strength;
}
