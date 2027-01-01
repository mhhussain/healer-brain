shader_type spatial;
render_mode unshaded, world_vertex_coords;

// The sea round the Drowned Abbey: black, slow, with the moon broken on it and foam along the stones.

uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec3 deep : source_color = vec3(0.015, 0.05, 0.065);
uniform vec3 mist : source_color = vec3(0.10, 0.23, 0.27);
uniform vec3 moon : source_color = vec3(0.62, 0.80, 0.86);
uniform vec4 land; // x and z of the abbey's floor, from and to

varying vec3 at;

void vertex() {
	at = VERTEX;
}

void fragment() {
	vec2 p = at.xz;
	vec4 a = texture(noise, p * 0.045 + vec2(TIME * 0.010, TIME * 0.006));
	vec4 b = texture(noise, p * 0.11 - vec2(TIME * 0.008, -TIME * 0.011));
	vec4 c = texture(noise, p * 0.012 + a.ga * 0.05);
	float slope = (a.r - b.g) * 0.9;
	vec3 to_eye = normalize(CAMERA_POSITION_WORLD - at);
	float flat_view = 1.0 - max(to_eye.y, 0.0);
	vec3 col = mix(deep, mist * 0.85, clamp(0.16 + flat_view * flat_view * (0.25 + 0.55 * smoothstep(0.35, 0.85, c.r)) + slope * 0.30, 0.0, 1.0));
	// small waves: thin pale strokes that come and go
	float crest = smoothstep(0.045, 0.0, abs(texture(noise, p * vec2(0.10, 0.17) + slope * 0.05 + vec2(TIME * 0.007, -TIME * 0.004)).a - 0.52)) * smoothstep(0.42, 0.72, b.r);
	col += (mist * 0.45 + moon * 0.06) * crest;
	col += moon * smoothstep(0.62, 0.92, a.r * 0.5 + b.a * 0.55) * smoothstep(0.4, 0.8, c.r) * 0.28;
	vec2 out_by = max(max(land.xy - p, p - land.zw), 0.0);
	float d = length(out_by);
	col = mix(col, mist * 1.5 + moon * 0.12, smoothstep(0.9, 0.1, d + (b.r - 0.5) * 1.4) * 0.7);
	col = mix(col, mist, smoothstep(6.0, 80.0, distance(CAMERA_POSITION_WORLD, at)) * 0.55);
	ALBEDO = col;
}
