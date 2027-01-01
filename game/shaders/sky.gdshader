shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, fog_disabled, depth_draw_never;

// The night over the drowned coast, on the inside of a great ball that goes with the camera: a pale
// band of sea-mist at the horizon, dark above, ragged cloud, a few stars and a low moon.

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 mist : source_color = vec3(0.17, 0.33, 0.37); // what the fog fades to, so that far things meet it
uniform vec3 high : source_color = vec3(0.03, 0.07, 0.11);
uniform vec3 moon : source_color = vec3(0.80, 0.90, 0.95);
uniform vec3 moon_dir = vec3(0.30, 0.155, 0.62);
uniform float dark = 0.0;

varying vec3 way;

void vertex() {
	way = VERTEX;
}

void fragment() {
	vec3 d = normalize(way);
	float up = max(d.y, 0.0);
	vec3 c = mix(mist, high, smoothstep(-0.02, 0.27, up));
	vec3 m = normalize(moon_dir);
	float near = max(dot(d, m), 0.0);
	// cloud, laid flat overhead so that it draws together towards the horizon
	vec2 flat_out = d.xz / (up + 0.16);
	vec4 a = texture(noise, flat_out * 0.055 + vec2(TIME * 0.0012, 0.0));
	vec4 b = texture(noise, flat_out * 0.17 - vec2(TIME * 0.0018, TIME * 0.0006));
	float cloud = smoothstep(0.42, 0.80, a.r * 0.7 + b.g * 0.42) * smoothstep(0.0, 0.13, up);
	// stars, where there is no cloud
	vec2 cell = d.xz / (up + 0.5) * 60.0;
	vec2 id = floor(cell);
	vec2 h = fract(sin(vec2(dot(id, vec2(127.1, 311.7)), dot(id, vec2(269.5, 183.3)))) * 43758.5);
	float star = smoothstep(0.10, 0.0, length(fract(cell) - 0.2 - h * 0.6)) * step(0.90, h.x) * h.y;
	c += moon * star * smoothstep(0.12, 0.4, up) * (1.0 - cloud) * 0.6;
	c += moon * (pow(near, 14.0) * 0.16 + pow(near, 90.0) * 0.25);
	float disc = smoothstep(0.99815, 0.99865, near);
	c = mix(c, moon * (0.92 + 0.16 * a.g), disc);
	vec3 lit = mix(high * 1.5, mist * 0.95, 0.55) + moon * (0.03 + 0.22 * pow(near, 8.0));
	c = mix(c, lit, cloud * mix(0.75, 0.55, disc));
	ALBEDO = mix(c, c * vec3(0.17, 0.24, 0.31), dark);
}
