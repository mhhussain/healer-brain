shader_type spatial;

// The Abbey's pillars: painted from the kit's one picture, and turned to dots where they stand between
// the camera and the hero.

#include "see_through.gdshaderinc"

uniform sampler2D paint : source_color, filter_linear_mipmap;

varying vec3 at;

void vertex() {
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	if (in_the_way(at, CAMERA_POSITION_WORLD, FRAGCOORD.xy)) {
		discard;
	}
	ALBEDO = texture(paint, UV).rgb;
	ROUGHNESS = 1.0;
}
