extends "res://tests/tools/fight.gd"

# A developer tool, not a test: fights one pack of Tollhaven in a window and prints what a frame asks
# of the machine. Run it on two versions to compare them. From the repo root (pack 13 is the most
# crowded, 25 the Keeper):
#   godot --path game --disable-vsync -s tests/tools/frame_cost.gd -- 13 6

var _f := 0
var _t := 0
var _s := {"draws": [], "tris": [], "ms": [], "proc": []}
func _process(_d: float) -> bool:
	_f += 1
	var now := Time.get_ticks_usec()
	if _f > 60:
		_s.draws.append(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME))
		_s.tris.append(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME))
		_s.proc.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
		_s.ms.append((now - _t) / 1000.0)
	_t = now
	if _f >= 460:
		for k in _s:
			_s[k].sort()
		print("frame_cost: draws median %d max %d | triangles median %d max %d | frame ms median %.1f p95 %.1f | script ms median %.2f | textures %.1f MB buffers %.1f MB objects %d" % [
			_s.draws[200], _s.draws[-1], _s.tris[200], _s.tris[-1], _s.ms[200], _s.ms[380], _s.proc[200],
			Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED) / 1048576.0, Performance.get_monitor(Performance.OBJECT_COUNT)])
		return true
	return false
