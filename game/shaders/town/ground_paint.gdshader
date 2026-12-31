shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_test_disabled, world_vertex_coords;

// Paints one thing into the picture of the ground (see light.gdshaderinc). COLOR says which:
// red a lamp, green the dark beside a wall, blue the nearness of land. A soft blot, brightest in
// its middle; UV2 is how much of the patch, each way, is not its edge.

varying flat vec2 solid;

void vertex() {
	solid = UV2;
}

void fragment() {
	vec2 e = abs(UV * 2.0 - 1.0);
	// how far out of the solid middle, from 0 to 1 at the edge, round at the corners
	vec2 o = max(e - solid, 0.0) / max(1.0 - solid, 0.001);
	float d = clamp(length(o), 0.0, 1.0);
	float soft = 1.0 - d;
	vec3 v = vec3(COLOR.r * soft * soft * (1.0 + d), COLOR.g * soft * soft, COLOR.b * soft);
	// the engine will turn this to screen colours: undo that, so that what is written is what is read
	ALBEDO = mix(v / 12.92, pow((v + 0.055) / 1.055, vec3(2.4)), step(0.04045, v));
}
