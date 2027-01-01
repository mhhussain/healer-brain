shader_type spatial;
render_mode unshaded, blend_premul_alpha, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// Small things in the air, moved by the graphics card alone: embers, smoke, drips, dust.
// Each one's own numbers: what it is, where in its life it began, how far it goes, how fast.

uniform float dark;

varying vec3 tint;
varying float body; // how much it hides what is behind it: smoke does, a spark does not
varying float life;

void vertex() {
	float kind = floor(INSTANCE_CUSTOM.x + 0.5);
	float seed = INSTANCE_CUSTOM.y;
	float far = INSTANCE_CUSTOM.z;
	float t = fract(TIME * INSTANCE_CUSTOM.w + seed);
	vec3 o = MODEL_MATRIX[3].xyz;
	float s = length(MODEL_MATRIX[0].xyz);
	float tall = 1.0;
	float a = 1.0;
	body = 0.0;
	if (kind < 0.5) { // an ember
		o += vec3(sin(t * 9.0 + seed * 40.0) * 0.28, t * far, cos(t * 7.0 + seed * 71.0) * 0.28) * vec3(t + 0.3, 1.0, t + 0.3);
		s *= 1.0 - t * 0.6;
		a = smoothstep(0.0, 0.08, t) * (1.0 - t) * (0.75 + 0.25 * sin(TIME * 17.0 + seed * 90.0));
	} else if (kind < 1.5) { // smoke, leaning with the wind off the sea
		o += vec3(-1.3 * t * t, t, 0.8 * t * t) * far;
		o.x += sin(t * 5.0 + seed * 30.0) * 0.15;
		s *= 0.45 + t * 2.0;
		a = smoothstep(0.0, 0.2, t) * (1.0 - t) * (1.0 - t);
		body = 0.95;
	} else if (kind < 2.5) { // a drip
		float fall = clamp(t * 4.0, 0.0, 1.0);
		o.y -= fall * fall * far;
		tall = 7.0;
		a = step(t, 0.25);
	} else { // dust hanging in the air
		o += vec3(sin(TIME * 0.21 + seed * 50.0), sin(TIME * 0.17 + seed * 80.0) * 0.5, cos(TIME * 0.19 + seed * 60.0)) * far;
		a = 0.5 + 0.5 * sin(TIME * 0.9 + seed * 100.0);
	}
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0] * s, INV_VIEW_MATRIX[1] * s * tall, INV_VIEW_MATRIX[2] * s, vec4(o, 1.0));
	// nothing drifts right in front of the lens, or shows from far off
	float away = length(MODELVIEW_MATRIX[3].xyz);
	a *= smoothstep(0.8, 3.5, away) * (1.0 - smoothstep(40.0, 70.0, away));
	tint = COLOR.rgb * COLOR.a * a;
	body *= COLOR.a * a;
	life = t;
}

void fragment() {
	float d = max(1.0 - length(UV * 2.0 - 1.0), 0.0);
	float f = body > 0.0 ? d * d * (3.0 - 2.0 * d) : d;
	ALBEDO = tint * f * (body > 0.0 ? 1.0 : 3.0) * (1.0 - dark * 0.7);
	ALPHA = body * f;
}
