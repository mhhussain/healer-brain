// The light of Tollhaven, shared by everything in it: a low moon, the glow of the sea-mist, pools
// of lamplight, and the fog. All of it is worked out here instead of by the engine's lights, in one
// pass, so that a hundred lamps cost a browser no more than one.
//
// `ground` is a picture of the town from straight above, painted once when the level is built
// (scripts/town/town_ground.gd): red is lamplight, green is shade, blue is how near land is.

uniform sampler2D ground : filter_linear, repeat_disable;
uniform sampler2D noise : filter_linear_mipmap, repeat_enable;
uniform vec4 ground_rect; // x, z, width, depth in metres
uniform vec3 moon_dir; // towards the moon
uniform vec3 moon : source_color;
uniform vec3 sky : source_color; // light from above and the sea
uniform vec3 deep : source_color; // light from below, and what the dark fades to
uniform vec3 lamp : source_color;
uniform vec3 fog : source_color;
uniform vec4 power; // moon, sky, lamp, fog
uniform vec4 hero; // where the player stands, and how far their own light carries
uniform float dark; // 1 when the lights go out
uniform vec4 beam; // the lighthouse's beam on the ground: where it begins, and which way it points
uniform vec4 beam_shape; // the slope of its sides, how far it reaches, how strong it is, how wide it begins

// The ground is lit as if always seen from well above, so that it is as bright underfoot as far off.
const vec3 FROM_ABOVE = vec3(0.0, 0.70710678, 0.0);

vec4 ground_at(vec2 xz) {
	return textureLod(ground, (xz - ground_rect.xy) / ground_rect.zw, 0.0);
}

float lamps_flicker(vec2 xz) {
	return 0.94 + 0.06 * sin(TIME * 7.0 + xz.x * 0.35) * sin(TIME * 4.3 + xz.y * 0.4);
}

// How brightly the lighthouse's beam falls on a spot.
float beam_on(vec2 p) {
	vec2 v = p - beam.xy;
	float along = dot(v, beam.zw);
	float across = abs(v.x * beam.w - v.y * beam.z);
	float side = beam_shape.w + max(along, 0.0) * beam_shape.x;
	return smoothstep(side, side * 0.72, across) * smoothstep(-0.2, 0.6, along) * smoothstep(beam_shape.y, beam_shape.y * 0.75, along) * beam_shape.z;
}

// Everything that shines on a spot, to be multiplied by its colour. `to_eye` is the way to the camera.
vec3 light_on(vec3 at, vec3 n, vec3 to_eye, float shade, float pool) {
	float m = max(dot(n, moon_dir), 0.0);
	vec3 l = moon * power.x * m * (1.0 - shade);
	l += mix(deep, sky, n.y * 0.5 + 0.5) * power.y;
	// what faces the camera is never quite lost
	l += sky * max(dot(n, to_eye), 0.0) * 0.55 * power.y;
	// lamplight drives the cold out of what it falls on
	l *= 1.0 - 0.45 * pool;
	l += lamp * pool * power.z * lamps_flicker(at.xz);
	l += vec3(1.0, 0.92, 0.70) * beam_on(at.xz) * (0.35 + 0.65 * max(n.y, 0.0));
	// a little warmth goes with the party, so that they are never lost in the dark
	vec2 d = at.xz - hero.xz;
	l += mix(sky, lamp, 0.45) * 0.32 * exp(-dot(d, d) / (hero.w * hero.w));
	return l;
}

vec3 in_the_dark(vec3 c) {
	return mix(c, c * vec3(0.17, 0.24, 0.31), dark);
}

// Mist that lies low and drifts.
float mist(vec2 xz) {
	vec4 a = textureLod(noise, xz * 0.015 + vec2(TIME * 0.0045, TIME * 0.002), 0.0);
	return smoothstep(0.34, 0.95, a.r * 0.72 + a.g * 0.42);
}
