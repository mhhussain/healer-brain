shader_type spatial;
render_mode unshaded, world_vertex_coords;

// Tollhaven's pillars: as every wall there, but they turn to dots where they stand between the camera
// and the hero. They have a shader to themselves because throwing dots away costs a little.

#define SEE_THROUGH
#include "town_body.gdshaderinc"
