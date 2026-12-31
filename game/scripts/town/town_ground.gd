class_name TownGround
extends SubViewport

# A picture of the town from straight above, painted once when it is built and again whenever a
# lamp is lit: red is lamplight, green is shade, blue is how near land is. Every surface of
# Tollhaven reads it (shaders/town/light.gdshaderinc), so lamplight, shadows and foam cost the
# same however many of them there are.

const PAINT := preload("res://shaders/town/ground_paint.gdshader")
const SHADE := preload("res://shaders/town/ground_shade.gdshader")
const SIDE := 2048

var rect := Rect2()

var _paint: ShaderMaterial
var _shade: ShaderMaterial
var _quad: PlaneMesh
var _blots: Array[Dictionary] = []
var _lamps: MultiMeshInstance3D
var _pools: Array[Dictionary] = []


## Covers that much of the world, with the moon in that direction.
func start(cover: Rect2, moon_dir: Vector3) -> void:
	# square, so that a metre is as long one way as the other
	var side := maxf(cover.size.x, cover.size.y)
	rect = Rect2(cover.get_center() - Vector2.ONE * side / 2.0, Vector2.ONE * side)
	size = Vector2i(SIDE, SIDE)
	own_world_3d = true
	msaa_3d = Viewport.MSAA_DISABLED
	render_target_update_mode = SubViewport.UPDATE_ONCE
	_paint = ShaderMaterial.new()
	_paint.shader = PAINT
	_shade = ShaderMaterial.new()
	_shade.shader = SHADE
	_shade.set_shader_parameter("moon_dir", moon_dir)
	_quad = PlaneMesh.new()
	_quad.size = Vector2.ONE
	var black := WorldEnvironment.new()
	black.environment = Environment.new()
	black.environment.background_mode = Environment.BG_COLOR
	black.environment.background_color = Color.BLACK
	add_child(black)
	var eye := Camera3D.new()
	eye.projection = Camera3D.PROJECTION_ORTHOGONAL
	eye.size = side
	eye.near = 1.0
	eye.far = 200.0
	add_child(eye)
	# looking straight down, with north at the top: the picture's u is x and its v is z
	eye.transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2), Vector3(rect.get_center().x, 100.0, rect.get_center().y))


func _place(at: Vector2, extent: Vector2) -> Transform3D:
	return Transform3D(Basis.from_scale(Vector3(extent.x, 1, extent.y)), Vector3(at.x, 0, at.y))


# A soft-edged patch: `r` is solid, and it fades over that many metres round it.
func _blot(r: Rect2, fade: float, color: Color) -> void:
	_blots.append({"rect": r, "fade": fade, "color": color})


func land(r: Rect2) -> void:
	_blot(r, 3.0, Color(0, 0, 1))


## The dark at the foot of something that stands on the floor.
func beside(r: Rect2, how_dark := 0.6, fade := 1.0) -> void:
	_blot(r, fade, Color(0, how_dark, 0))


## A pool of lamplight.
func pool(at: Vector3, radius: float, strength := 1.0) -> void:
	_pools.append({"at": Vector2(at.x, at.z), "r": radius, "s": strength})


## Shade from everything in that batch of models.
func shade_of(many: MultiMesh) -> void:
	var node := MultiMeshInstance3D.new()
	node.multimesh = many
	node.material_override = _shade
	# its shadow falls outside its own bounds
	node.extra_cull_margin = 16.0
	add_child(node)


func paint() -> void:
	for b in _blots:
		var r: Rect2 = b.rect
		var whole: Rect2 = r.grow(b.fade)
		add_child(_patch(whole, r.size / whole.size, b.color))
	_blots.clear()
	_paint_pools()


func _patch(whole: Rect2, solid: Vector2, color: Color) -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in [0, 1, 2, 0, 2, 3]:
		var uv: Vector2 = [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)][i]
		st.set_uv(uv)
		st.set_uv2(solid)
		st.set_color(color)
		var at := whole.position + whole.size * uv
		st.add_vertex(Vector3(at.x, 0, at.y))
	var node := MeshInstance3D.new()
	node.mesh = st.commit()
	node.material_override = _paint
	return node


func _paint_pools() -> void:
	if _lamps == null:
		_lamps = MultiMeshInstance3D.new()
		_lamps.material_override = _paint
		add_child(_lamps)
	var many := MultiMesh.new()
	many.transform_format = MultiMesh.TRANSFORM_3D
	many.use_colors = true
	var one := _patch(Rect2(-0.5, -0.5, 1, 1), Vector2.ZERO, Color.WHITE)
	many.mesh = one.mesh
	one.free()
	many.instance_count = _pools.size()
	for i in _pools.size():
		var p := _pools[i]
		many.set_instance_transform(i, _place(p.at, Vector2.ONE * p.r * 2.0))
		many.set_instance_color(i, Color(p.s, 0, 0))
	_lamps.multimesh = many
	render_target_update_mode = SubViewport.UPDATE_ONCE
