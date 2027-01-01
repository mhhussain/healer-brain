// What stands between the camera and the hero is drawn as a mesh of dots, open in the middle.

uniform vec3 hero_at; // the hero's chest

bool in_the_way(vec3 at, vec3 eye, vec2 pixel) {
	vec3 line = hero_at - eye;
	float along = dot(at - eye, line) / max(dot(line, line), 0.001);
	if (along > 0.93) {
		return false;
	}
	float gap = distance(at, eye + line * max(along, 0.0));
	float solid = smoothstep(0.9, 2.1, gap);
	// a four by four pattern of dots, each going at its own level
	vec2 c = floor(mod(pixel, 4.0));
	float level = fract(52.9829189 * fract(dot(c, vec2(0.06711056, 0.00583715))));
	return solid < level * 0.98 + 0.01;
}
