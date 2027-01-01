shader_type spatial;
render_mode unshaded, world_vertex_coords;

// Every wall, roof, boat and barrel in Tollhaven. The model says what each face is: its colour
// (kept as a square root, for the sake of the darks; the alpha is how still it stands in the
// wind), which painted surface it wears and how much it glows.

#include "town_body.gdshaderinc"
