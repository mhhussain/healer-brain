shader_type sky;
// The sky over the harbour: a drowned teal, a low moon behind thin cloud, a few stars.
uniform sampler2D cloud : repeat_enable, filter_linear_mipmap;
uniform vec3 moon = vec3(0.34, 0.26, -1.0);

void sky() {
	float h = clamp(EYEDIR.y, 0.0, 1.0);
	vec3 low = vec3(0.115, 0.27, 0.315);
	vec3 high = vec3(0.012, 0.045, 0.07);
	vec3 c = mix(low, high, pow(h, 0.55));
	vec3 m = normalize(moon);
	float d = distance(EYEDIR, m);
	float disc = smoothstep(0.052, 0.049, d);
	c += vec3(0.2, 0.42, 0.44) * exp(-d * 5.5) + vec3(0.35, 0.5, 0.46) * exp(-d * 22.0);
	vec2 p = EYEDIR.xz / (EYEDIR.y + 0.22);
	float n = texture(cloud, p * 0.09 + TIME * 0.0016).r * 0.65 + texture(cloud, p * 0.24 - TIME * 0.0025).r * 0.35;
	float veil = smoothstep(0.42, 0.75, n) * smoothstep(0.0, 0.16, h);
	// its seas, and an edge that falls away
	vec2 face = (EYEDIR.xy - m.xy) / 0.052;
	float seas = smoothstep(0.4, 0.66, texture(cloud, face * 0.13 + vec2(0.31, 0.12)).r * 0.6 + texture(cloud, face * 0.37).r * 0.4);
	vec3 bright = mix(vec3(0.93, 0.92, 0.80), vec3(0.60, 0.68, 0.64), seas * 0.85) * (1.0 - 0.28 * dot(face, face));
	c = mix(c, bright, disc * (1.0 - veil * 0.7));
	// moonlit edges on the cloud
	c = mix(c, vec3(0.07, 0.16, 0.19) + vec3(0.22, 0.32, 0.32) * exp(-d * 4.0), veil * 0.7);
	vec2 s = floor(EYEDIR.xy * 210.0);
	float r = fract(sin(dot(s, vec2(12.9898, 78.233))) * 43758.5453);
	float star = step(0.9965, r) * smoothstep(0.1, 0.4, h) * (1.0 - veil);
	vec2 f = fract(EYEDIR.xy * 210.0) - 0.5;
	c += vec3(0.75, 0.85, 0.85) * star * smoothstep(0.32, 0.0, length(f)) * (0.6 + 0.4 * sin(TIME * 2.0 + r * 900.0));
	COLOR = c;
}
