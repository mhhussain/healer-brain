shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// The lighthouse's beam in the misty air. UV.x runs out along it, UV.y across.

uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 color : source_color = vec3(1.0, 0.93, 0.74);
uniform float strength = 0.3;

void fragment() {
	float across = 1.0 - abs(UV.y * 2.0 - 1.0);
	float along = 1.0 - UV.x;
	float air = 0.65 + 0.7 * texture(noise, vec2(UV.x * 0.9 - TIME * 0.012, UV.y * 0.22 + TIME * 0.006)).r;
	ALBEDO = color * strength * air * smoothstep(0.0, 0.7, across) * along * sqrt(along) * smoothstep(0.0, 0.03, UV.x);
}
