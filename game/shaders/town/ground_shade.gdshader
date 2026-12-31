shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_test_disabled, world_vertex_coords;

// Draws the shadow that a model throws on the floor: every corner slid along the moonlight until
// it lands. Used once, when the picture of the ground is painted.

uniform vec3 moon_dir;

void vertex() {
	float h = max(VERTEX.y, 0.0);
	VERTEX.xz -= moon_dir.xz / moon_dir.y * h;
	VERTEX.y = 0.5;
}

void fragment() {
	ALBEDO = vec3(0.0, 1.0, 0.0);
}
