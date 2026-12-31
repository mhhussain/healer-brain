shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never;
// Black harbour water. The town stands upside down beneath it; the ripples break it up.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D ripple : repeat_enable, filter_linear_mipmap;
uniform vec4 deep : source_color = vec4(0.015, 0.06, 0.08, 1.0);
uniform vec4 sheen : source_color = vec4(0.3, 0.62, 0.68, 1.0);
varying vec3 at;
varying float away;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	away = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}

void fragment() {
	vec2 p = at.xz;
	vec2 a = texture(ripple, p * vec2(0.045, 0.11) + vec2(TIME * 0.012, TIME * 0.02)).rg - 0.5;
	vec2 b = texture(ripple, p * vec2(0.13, 0.31) - vec2(TIME * 0.018, TIME * 0.011)).rg - 0.5;
	vec2 n = a + b * 0.7;
	float reach = clamp(14.0 / max(away, 1.0), 0.05, 1.0);
	vec2 uv = SCREEN_UV + n * vec2(0.03, 0.16) * reach;
	vec3 under = texture(screen, uv).rgb;
	// smear upright, as light does on moving water
	under += texture(screen, uv + vec2(0.0, 0.035 * reach)).rgb;
	under += texture(screen, uv - vec2(0.0, 0.035 * reach)).rgb;
	under /= 3.0;
	float face = pow(1.0 - abs(dot(normalize(NORMAL), normalize(VIEW))), 3.0);
	vec3 c = mix(deep.rgb, under * 0.95 + deep.rgb * 0.4, 0.45 + 0.5 * face);
	float glint = smoothstep(0.36, 0.5, n.x + n.y * 0.6);
	c += sheen.rgb * glint * 0.16;
	ALBEDO = c;
}
