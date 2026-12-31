shader_type spatial;
// The chest: its colours are in its corners, with how much of a metal each is in their alpha.
uniform vec4 glow : source_color = vec4(1.0, 0.75, 0.35, 1.0);
uniform float lit = 0.0;
varying vec3 spot;

void vertex() {
	spot = VERTEX;
}

void fragment() {
	ALBEDO = COLOR.rgb;
	METALLIC = COLOR.a * 0.35;
	ROUGHNESS = mix(0.8, 0.38, COLOR.a);
	SPECULAR = mix(0.3, 0.8, COLOR.a);
	// the light within, on what lies in it
	float inside = smoothstep(1.02, 0.7, abs(spot.x)) * smoothstep(0.62, 0.4, abs(spot.z)) * smoothstep(0.3, 0.7, spot.y);
	EMISSION = COLOR.rgb * glow.rgb * inside * lit * 1.6;
}
