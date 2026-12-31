shader_type spatial;
render_mode unshaded, cull_disabled;
// The town and the quay: all their light is painted in. What rides on the water rocks with it.
uniform sampler2D paint : source_color, filter_linear_mipmap;
uniform vec4 mist : source_color = vec4(0.09, 0.2, 0.25, 1.0);
uniform float near = 40.0;
uniform float far = 150.0;
uniform float thick : hint_range(0.0, 1.0) = 0.55;
uniform float up = 1.0;
// for the likeness in the water: nothing of it shows above the surface
uniform bool drowned = false;
varying float away;
varying float height;

void vertex() {
	if (COLOR.r > 0.05) {
		float t = TIME * 0.9 + COLOR.r * 9.0;
		VERTEX.y += sin(t) * 0.09;
		VERTEX.x += sin(t * 0.7) * 0.03 * VERTEX.y;
	}
	height = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	away = -(MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).z;
}

void fragment() {
	if (drowned && height > 0.0) {
		discard;
	}
	vec3 c = texture(paint, UV).rgb;
	// a night's contrast, and warmth where there is lamplight
	float lum = dot(c, vec3(0.3, 0.55, 0.15));
	c = c * mix(0.42, 1.05, smoothstep(0.0, 0.55, lum)) * mix(vec3(0.86, 0.98, 1.06), vec3(1.12, 0.92, 0.62), smoothstep(0.25, 0.8, lum));
	// windows and lamps breathe a little
	float hot = smoothstep(0.75, 1.0, c.r) * smoothstep(0.5, 0.2, c.b);
	c *= 1.0 + hot * 0.06 * sin(TIME * 3.0 + UV.x * 400.0);
	float m = smoothstep(near, far, away) * thick;
	ALBEDO = mix(c, mist.rgb, m * (1.0 - 0.6 * hot));
}
