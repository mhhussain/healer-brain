class_name TownLayout
extends RefCounted

# What stands where in Tollhaven, as data: each room's floor, walls and furniture by name. The
# pieces are in assets/town and are made by tools/art/town. Change a line here to move a barrel.

## Two painted surfaces, their colours and how wet it is, for each kind of floor.
const FLOORS := {
	"cobble": {"a": "cobble", "b": "silt", "tint_a": Color("74807a"), "tint_b": Color("5f6353"), "size_a": 4.2, "size_b": 4.6, "patches": 0.20, "wet": 0.62, "gloss": 0.6},
	"strand": {"a": "deck", "b": "silt", "tint_a": Color("7c7258"), "tint_b": Color("6d6a4e"), "size_a": 3.4, "size_b": 4.6, "patches": 0.42, "wet": 0.55, "gloss": 0.45},
	"salt": {"a": "silt", "b": "cobble", "tint_a": Color("8d8b74"), "tint_b": Color("6f7565"), "size_a": 5.2, "size_b": 4.2, "patches": 0.34, "wet": 0.50, "gloss": 0.5},
	"soot": {"a": "boards", "b": "brick", "tint_a": Color("6a5140"), "tint_b": Color("6e4c40"), "size_a": 3.2, "size_b": 3.4, "patches": 0.30, "wet": 0.25, "gloss": 0.35},
	"boards": {"a": "boards", "b": "silt", "tint_a": Color("7f6d50"), "tint_b": Color("5b5a4a"), "size_a": 3.4, "size_b": 4.6, "patches": 0.10, "wet": 0.40, "gloss": 0.5},
	"flags": {"a": "flags", "b": "cobble", "tint_a": Color("6c747a"), "tint_b": Color("596064"), "size_a": 5.0, "size_b": 4.0, "patches": 0.18, "wet": 0.48, "gloss": 0.6},
	"hall": {"a": "flags", "b": "flags", "tint_a": Color("646b76"), "tint_b": Color("525a68"), "size_a": 4.0, "size_b": 7.6, "patches": 0.35, "wet": 0.34, "gloss": 0.8},
	"store": {"a": "brick", "b": "silt", "tint_a": Color("7e6660"), "tint_b": Color("66655f"), "size_a": 3.4, "size_b": 4.6, "patches": 0.18, "wet": 0.42, "gloss": 0.4},
	"yard": {"a": "silt", "b": "deck", "tint_a": Color("8a7450"), "tint_b": Color("745c40"), "size_a": 5.0, "size_b": 3.4, "patches": 0.36, "wet": 0.34, "gloss": 0.3},
	"sawdust": {"a": "boards", "b": "silt", "tint_a": Color("84683f"), "tint_b": Color("9a7c4a"), "size_a": 3.4, "size_b": 4.2, "patches": 0.45, "wet": 0.10, "gloss": 0.2},
	"dock": {"a": "ashlar", "b": "silt", "tint_a": Color("7c7563"), "tint_b": Color("6b624a"), "size_a": 5.0, "size_b": 4.6, "patches": 0.34, "wet": 0.58, "gloss": 0.5},
	"pier": {"a": "deck", "b": "deck", "tint_a": Color("73787a"), "tint_b": Color("5c6466"), "size_a": 3.6, "size_b": 3.6, "turn_a": 1.0, "patches": 0.0, "wet": 0.46, "gloss": 0.7},
	"reef": {"a": "flags", "b": "crust", "tint_a": Color("6c7a82"), "tint_b": Color("56665f"), "size_a": 5.4, "size_b": 2.6, "patches": 0.24, "wet": 0.60, "gloss": 0.8},
}

const STYLES := {
	"S": {"floor": "cobble", "wall": ["wall_stone", "wall_stone", "wall_stone_grate", "wall_stone_weed"], "low": ["low_stone", "low_stone", "low_stone_worn", "low_stone_weed"], "quay": ["quay_stone", "quay_ladder", "quay_chain"], "pier": "post_corner"},
	"H": {"like": "S",
		"fronts": {"N0": ["stall_crab", "house_tall", "stall_fish", "-"], "N1": ["stall_eel", "stall_fish", "stall_crab", "house_plaster"], "E0": ["house_gable"], "E1": ["-", "stall_eel", "house_plaster", "stall_fish", "house_tall", "house_blind"]}},
	# the net quarter: tarred boards on piles
	"W1": {"floor": "strand", "wall": ["wall_plank"], "low": ["low_wood", "low_wood", "low_net"], "quay": ["quay_pile"], "pier": "post_pile",
		"fronts": {"N0": ["shed_loft", "shed_net", "house_plaster", "shed_net", "shed_loft", "shed_salt", "shed_net", "house_gable"], "E0": ["shed_net"], "E1": ["-", "shed_net", "house_plaster", "shed_salt", "shed_net"]}},
	"W2": {"like": "W1", "floor": "salt",
		"fronts": {"N0": ["shed_salt"], "N1": ["shed_net", "wall_plank", "shed_salt", "wall_plank", "shed_net"], "E0": ["shed_loft"], "E1": ["-", "wall_plank", "shed_salt", "wall_plank", "shed_net"]}},
	"W3": {"like": "W1", "floor": "soot", "wall": ["smoke_wall", "smoke_wall"], "low": ["low_wood"],
		"fronts": {"N0": ["smoke_oven", "smoke_wall", "smoke_wall"], "N1": ["smoke_wall", "smoke_oven", "smoke_wall"], "E0": ["smoke_wall"], "E1": ["smoke_wall", "smoke_oven", "smoke_wall", "wall_vats", "wall_vats", "wall_vats"]}},
	"WB": {"like": "W1", "floor": "boards", "wall": ["loft_wall", "loft_window"], "low": ["low_net", "low_wood"],
		"fronts": {"N0": ["loft_wall", "loft_window", "loft_wall", "loft_wall", "loft_wall", "loft_wall", "loft_wall", "loft_window", "loft_wall"], "E0": ["loft_wall", "loft_window", "loft_wall", "loft_window", "loft_wall", "loft_window", "loft_wall", "loft_window", "loft_wall"]}},
	"A1": {"floor": "cobble", "wall": ["wall_stone", "wall_stone_grate", "wall_stone_weed"], "low": ["low_stone", "low_stone_worn", "low_wood", "low_stone_weed"], "quay": ["quay_stone", "quay_chain"], "pier": "post_corner",
		"fronts": {"N0": ["tenement", "house_tall", "tenement", "house_blind", "tenement", "house_gable", "tenement", "house_tall", "house_blind", "-"]}},
	# the custom quarter: cut stone
	"N1": {"floor": "flags", "wall": ["wall_stone", "wall_stone_grate"], "low": ["low_custom"], "quay": ["quay_stone", "quay_stone", "quay_chain"], "pier": "post_corner",
		"fronts": {"N0": ["shop_candle", "-"], "N1": ["shop_chandler", "house_stone", "shop_candle", "house_stone", "shop_chandler"], "E1": ["wall_stone", "shop_candle", "house_stone", "shop_chandler", "house_stone", "house_tall"]}},
	"N2": {"like": "N1", "floor": "hall", "wall": ["count_wall", "count_window"],
		"fronts": {"N0": ["count_wall", "count_window", "count_wall"], "N1": ["count_wall", "count_window", "count_wall", "count_window", "count_wall", "count_wall"], "E0": ["count_window", "count_wall", "count_window", "strongroom", "count_wall", "count_window", "count_wall", "count_window"]}},
	"N3": {"like": "N1", "floor": "store", "wall": ["store_wall", "store_shelves"],
		"fronts": {"N0": ["store_wall", "store_shelves", "store_wall", "store_shelves", "store_wall"], "N1": ["store_wall", "store_shelves", "store_wall", "store_shelves", "store_wall"], "E0": ["store_shelves", "store_wall", "store_wall", "store_shelves", "store_wall", "store_wall", "store_shelves", "store_wall"]}},
	"NB": {"like": "N1", "floor": "hall", "wall": ["hall_wall", "hall_banner"],
		"fronts": {"N0": ["hall_wall", "hall_banner", "hall_wall", "hall_wall", "hall_banner", "hall_wall", "hall_wall", "hall_banner", "hall_wall"], "E0": ["hall_banner", "hall_wall", "hall_wall", "hall_banner", "hall_wall", "hall_wall", "hall_banner", "hall_wall", "hall_wall"]}},
	# the yards: raw timber
	"A2": {"floor": "yard", "wall": ["wall_plank"], "low": ["low_timber"], "quay": ["quay_pile", "quay_stone"], "pier": "post_pile",
		"fronts": {"N0": ["rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed", "rope_shed"]}},
	"E1": {"like": "A2", "low": ["low_timber", "low_stone_worn"],
		"fronts": {"N0": ["shed_boat", "house_tall", "shed_forge", "shed_boat", "house_gable", "shed_boat", "house_plaster", "shed_forge"], "E0": ["house_gable"], "E1": ["-", "house_plaster", "shed_forge", "house_blind", "house_gable"]}},
	"E2": {"like": "A2", "wall": ["wall_logs", "wall_planks"],
		"fronts": {"N0": ["wall_logs", "wall_planks", "wall_logs", "wall_logs", "wall_plank"], "N1": ["wall_planks"], "E0": ["wall_planks", "wall_logs", "wall_logs", "wall_plank", "wall_planks", "wall_logs", "wall_planks", "wall_logs"]}},
	"E3": {"like": "A2", "floor": "sawdust", "wall": ["wall_saws", "wall_plank"],
		"fronts": {"N0": ["wall_saws", "wall_logs", "wall_plank"], "N1": ["wall_planks", "wall_saws", "wall_logs"], "E0": ["wall_saws", "wall_planks", "wall_saws", "wall_logs", "wall_saws", "wall_planks", "wall_logs", "wall_saws"]}},
	"EB": {"like": "A2", "floor": "dock", "wall": ["dock_wall"], "low": ["low_timber", "low_stone_worn"], "quay": ["quay_stone", "quay_chain"], "pier": "post_corner",
		"fronts": {"N0": ["dock_wall", "dock_wall", "dock_stair", "dock_wall", "dock_wall", "dock_wall", "dock_wall", "dock_stair", "dock_wall", "dock_wall"], "E0": ["dock_wall", "dock_wall", "dock_wall", "dock_stair", "dock_wall", "dock_wall", "dock_wall", "dock_wall", "dock_wall"]}},
	# out to sea
	"M": {"floor": "pier", "wall": ["pier_screen", "pier_screen", "pier_screen_net"], "low": ["low_pier"], "quay": ["quay_pile"], "pier": "post_pile"},
	"F": {"floor": "reef", "wall": ["wall_sea", "wall_sea_rail"], "low": ["low_sea"], "quay": ["quay_rock"], "pier": "post_corner"},
}

## How far a piece's middle stands from the wall it is against, where it is not the usual 0.32 m.
## Units keep half a metre from walls, so whatever is no deeper than that is in nobody's way.
const REACH := {"lamp_wall": 0.0, "bunting": 0.0, "gull_sits": -0.3, "sea_stair": -0.6}

## What stands in each room: piece; the wall it is against (N, E, S or W) and how far along it from
## the room's north-west corner, or "F" for flat on the floor and two distances from that corner;
## and changes to it: turn, size, tint, y, off (metres from the wall).
const FURNITURE := {
	"S": [
		["gate_arch", "N", 4.1, 0], ["gate_arch", "N", 11.9, 0],
		["tide_board", "N", 13.9, 0], ["crates_a", "E", 2.2, 0], ["barrels_a", "E", 8.6, 0], ["sacks_a", "E", 11.0, 0],
		["lamp_wall", "E", 6.0, 0], ["coil", "F", 13.6, 12.6], ["bollard", "S", 1.0, 0], ["bollard", "S", 15.0, 0],
		["weed_patch", "F", 3.4, 11.8], ["weed_patch", "F", 11.0, 9.4], ["drain", "F", 8.0, 1.4],
		["gull_sits", "S", 4.0, 0, {"y": 1.32, "turn": 160}], ["gull_sits", "W", 9.0, 0, {"y": 1.32, "turn": 40}],
	],
	"H": [
		["mosaic", "F", 20.0, 16.0],
		["gutter", "F", 6.0, 8.0], ["gutter", "F", 10.0, 8.0], ["gutter", "F", 14.0, 8.0], ["gutter", "F", 26.0, 8.0], ["gutter", "F", 30.0, 8.0], ["gutter", "F", 34.0, 8.0],
		["gutter", "F", 6.0, 24.6], ["gutter", "F", 10.0, 24.6], ["gutter", "F", 14.0, 24.6], ["gutter", "F", 26.0, 24.6], ["gutter", "F", 30.0, 24.6], ["gutter", "F", 34.0, 24.6],
		["drain", "F", 18.0, 8.0], ["drain", "F", 22.0, 24.6],
		["fish_spill", "F", 29.0, 3.0], ["fish_spill", "F", 36.6, 17.6], ["fish_spill", "F", 4.0, 3.2], ["fish_spill", "F", 11.0, 26.6],
		["floor_planks", "F", 18.6, 29.4, {"turn": 90}], ["floor_planks", "F", 2.4, 14.6], ["weed_patch", "F", 7.6, 19.4], ["weed_patch", "F", 33.0, 28.0], ["weed_patch", "F", 24.4, 5.0],
		["crab_pots", "S", 3.0, 0], ["tubs", "S", 6.0, 0], ["gutting_table", "S", 9.4, 0], ["crates_a", "S", 13.4, 0], ["barrels_a", "S", 25.4, 0], ["crab_pots", "S", 29.4, 0],
		["gutting_table", "W", 13.0, 0], ["tubs", "W", 16.4, 0], ["crab_pots", "W", 20.4, 0], ["sacks_a", "W", 25.0, 0], ["crates_a", "W", 29.6, 0],
		["tide_board", "N", 24.2, 0, {"off": 0.12}], ["hand_cart", "E", 11.8, 0], ["lamp_wall", "E", 11.0, 0], ["lamp_wall", "N", 16.0, 0],
		["bunting", "N", 2.0, 0], ["bunting", "N", 9.0, 0], ["bunting", "N", 30.0, 0], ["bunting", "N", 25.0, 0],
		["gull_sits", "S", 11.0, 0, {"y": 1.32, "turn": 170}], ["gull_sits", "W", 18.4, 0, {"y": 1.32, "turn": 20}], ["gull_sits", "S", 31.0, 0, {"y": 1.32, "turn": 90}],
	],
	"W1": [
		["net_spread", "F", 8.0, 7.0, {"turn": 12}], ["net_spread", "F", 24.0, 19.0, {"turn": -20}], ["net_spread", "F", 27.0, 6.4, {"turn": 84}],
		["net_rack", "N", 13.9, 0], ["net_heap", "N", 5.0, 0], ["float_string", "N", 16.6, 0, {"off": 0.05}], ["oars", "N", 27.6, 0], ["barrels_a", "N", 22.6, 0],
		["net_rack", "E", 21.0, 0], ["net_heap", "E", 26.0, 0], ["crab_pots", "E", 13.8, 0],
		["net_heap", "S", 4.0, 0], ["tubs", "S", 9.0, 0], ["crates_a", "S", 14.6, 0], ["net_heap", "S", 21.0, 0], ["barrels_a", "S", 27.0, 0],
		["crab_pots", "W", 12.0, 0], ["net_heap", "W", 17.2, 0], ["sacks_a", "W", 23.0, 0],
		["weed_patch", "F", 16.0, 13.0], ["weed_patch", "F", 5.0, 21.6], ["floor_planks", "F", 13.0, 23.0], ["coil", "F", 18.4, 26.8], ["coil", "F", 0.7, 20.4],
		["lamp_wall", "N", 10.6, 0], ["lamp_wall", "N", 25.4, 0], ["lamp_wall", "E", 16.0, 0],
		["gull_sits", "S", 12.0, 0, {"y": 1.32, "turn": 200}], ["gull_sits", "W", 14.4, 0, {"y": 1.32, "turn": 60}],
	],
	"W2": [
		["salt_pan", "F", 5.6, 19.4], ["salt_pan", "F", 5.6, 24.4], ["salt_pan", "F", 10.4, 19.4], ["salt_pan", "F", 10.4, 24.4], ["salt_pan", "F", 5.6, 14.4],
		["rack_fish", "N", 16.0, 0, {"off": 0.4}], ["rack_fish", "N", 24.0, 0, {"off": 0.4}], ["rack_fish", "E", 14.0, 0, {"off": 0.4}], ["rack_fish", "E", 22.0, 0, {"off": 0.4}],
		["salt_heap", "W", 12.0, 0], ["salt_heap", "W", 21.8, 0], ["salt_heap", "S", 3.6, 0], ["salt_heap", "S", 13.4, 0], ["sacks_a", "S", 8.0, 0],
		["tubs", "S", 19.0, 0], ["crates_a", "S", 24.0, 0], ["barrels_a", "E", 28.2, 0], ["net_heap", "W", 4.0, 0],
		["fish_spill", "F", 22.0, 12.0], ["weed_patch", "F", 18.0, 24.0], ["weed_patch", "F", 26.0, 17.0], ["net_spread", "F", 20.0, 6.0, {"turn": 30}],
		["lamp_wall", "N", 20.0, 0, {"off": -0.05}], ["lamp_wall", "E", 18.2, 0, {"off": -0.05}],
		["gull_sits", "S", 10.4, 0, {"y": 1.32, "turn": 170}], ["gull_sits", "S", 21.6, 0, {"y": 1.32, "turn": 200}], ["gull_sits", "W", 8.0, 0, {"y": 1.32, "turn": 60}],
	],
	"W3": [
		["ash_grate", "F", 7.0, 8.0], ["ash_grate", "F", 15.0, 14.0, {"turn": 90}], ["ash_grate", "F", 23.0, 13.0], ["ash_grate", "F", 9.0, 22.0, {"turn": 90}],
		["wood_pile", "S", 3.0, 0, {"off": 0.4}], ["wood_pile", "S", 13.0, 0, {"off": 0.4}], ["barrels_a", "S", 20.0, 0], ["tubs", "S", 25.0, 0],
		["wood_pile", "W", 6.0, 0, {"off": 0.4}], ["barrels_a", "W", 12.0, 0], ["gutting_table", "W", 18.0, 0], ["barrels_a", "W", 25.0, 0], ["wood_pile", "W", 30.4, 0, {"off": 0.4}],
		["wood_pile", "N", 6.0, 0, {"off": 0.4}], ["tubs", "N", 10.4, 0], ["wood_pile", "E", 16.8, 0, {"off": 0.4}],
		["fish_spill", "F", 21.0, 24.0], ["floor_planks", "F", 13.0, 28.0, {"turn": 60}], ["drain", "F", 24.0, 27.6, {"turn": 90}],
	],
	"WB": [
		["web_floor", "F", 18.0, 16.0], ["hask_bower", "N", 18.0, 0, {"off": 0.28}],
		["oars", "N", 6.2, 0], ["float_string", "N", 30.0, 0, {"off": 0.12}], ["float_string", "E", 10.0, 0, {"off": 0.12}], ["oars", "E", 18.0, 0], ["net_heap", "E", 26.0, 0], ["float_string", "E", 34.0, 0, {"off": 0.12}],
		["net_heap", "S", 4.0, 0], ["crab_pots", "S", 9.0, 0], ["net_heap", "S", 25.0, 0], ["barrels_a", "S", 32.0, 0],
		["net_heap", "W", 6.0, 0], ["net_heap", "W", 16.0, 0], ["crab_pots", "W", 22.0, 0], ["sacks_a", "W", 30.0, 0], ["coil", "F", 0.7, 10.0], ["coil", "F", 13.0, 35.2],
		["lamp_wall", "N", 10.0, 0, {"off": 0.08}], ["lamp_wall", "N", 26.0, 0, {"off": 0.08}], ["lamp_wall", "E", 8.0, 0, {"off": 0.08}], ["lamp_wall", "E", 28.0, 0, {"off": 0.08}],
	],
	"A1": [
		["gutter", "F", 2.0, 6.6], ["gutter", "F", 6.0, 6.6], ["gutter", "F", 10.0, 6.6], ["gutter", "F", 14.0, 6.6], ["gutter", "F", 18.0, 6.6], ["gutter", "F", 22.0, 6.6], ["gutter", "F", 26.0, 6.6], ["gutter", "F", 30.0, 6.6], ["gutter", "F", 34.0, 6.6],
		["drain", "F", 12.0, 6.6], ["drain", "F", 28.0, 6.6],
		["washing", "N", 5.7, 0, {"off": 0.0}], ["washing", "N", 17.0, 0, {"off": 0.0}], ["rain_butt", "N", 3.8, 0], ["rain_butt", "N", 15.2, 0], ["crates_a", "N", 9.6, 0], ["sacks_a", "N", 25.2, 0], ["rain_butt", "N", 30.4, 0],
		["barrels_a", "S", 6.0, 0], ["crates_a", "S", 14.0, 0], ["tubs", "S", 20.0, 0], ["sacks_a", "S", 27.0, 0], ["barrels_a", "S", 33.0, 0],
		["lamp_wall", "N", 7.6, 0], ["lamp_wall", "N", 19.0, 0], ["lamp_wall", "N", 30.0, 0], ["fish_spill", "F", 21.0, 3.0], ["weed_patch", "F", 9.0, 8.2], ["weed_patch", "F", 31.4, 2.6],
	],
	"N1": [
		["paving_cross", "F", 4.0, 20.0], ["paving_cross", "F", 8.0, 20.0], ["paving_cross", "F", 12.0, 20.0], ["paving_cross", "F", 20.0, 20.0], ["paving_cross", "F", 24.0, 20.0], ["paving_cross", "F", 28.0, 20.0],
		["paving_cross", "F", 16.0, 4.0, {"turn": 90}], ["paving_cross", "F", 16.0, 8.0, {"turn": 90}], ["paving_cross", "F", 16.0, 12.0, {"turn": 90}], ["paving_cross", "F", 16.0, 16.0, {"turn": 90}], ["paving_cross", "F", 16.0, 24.0, {"turn": 90}], ["paving_cross", "F", 16.0, 28.0, {"turn": 90}],
		["signpost", "S", 0.9, 0], ["signpost", "N", 13.0, 0], ["crates_a", "S", 6.0, 0], ["barrels_a", "S", 24.0, 0], ["sacks_a", "S", 29.0, 0], ["crates_a", "W", 14.0, 0], ["barrels_a", "W", 22.0, 0],
		["drain", "F", 7.0, 11.0], ["drain", "F", 25.0, 26.0], ["weed_patch", "F", 10.0, 26.6], ["coil", "F", 31.3, 14.0], ["tide_board", "W", 28.0, 0, {"off": 0.12}],
		["lamp_wall", "N", 22.0, 0], ["lamp_wall", "E", 14.0, 0], ["lamp_wall", "E", 24.0, 0],
		["gull_sits", "W", 18.0, 0, {"y": 1.28, "turn": 60}], ["gull_sits", "S", 20.6, 0, {"y": 1.28, "turn": 160}],
	],
	"N2": [
		["carpet", "F", 15.0, 24.0, {"turn": 90}], ["carpet", "F", 15.0, 20.0, {"turn": 90}], ["carpet", "F", 15.0, 16.0, {"turn": 90}], ["carpet", "F", 15.0, 12.0, {"turn": 90}], ["carpet", "F", 15.0, 8.0, {"turn": 90}], ["carpet", "F", 15.0, 4.0, {"turn": 90}],
		["desk_tall", "N", 2.2, 0], ["desk_tall", "N", 5.6, 0], ["ledger_stack", "N", 8.4, 0], ["desk_tall", "N", 22.0, 0], ["ledger_stack", "N", 25.4, 0], ["desk_tall", "N", 29.0, 0], ["desk_tall", "N", 34.0, 0], ["ledger_stack", "N", 40.0, 0],
		["desk_tall", "W", 5.0, 0], ["desk_tall", "W", 9.4, 0], ["ledger_stack", "W", 13.0, 0], ["desk_tall", "W", 17.0, 0], ["coin_chest", "W", 23.0, 0],
		["desk_tall", "S", 22.0, 0], ["ledger_stack", "S", 27.0, 0], ["desk_tall", "S", 32.0, 0], ["coin_chest", "S", 38.0, 0], ["ledger_stack", "S", 4.0, 0],
		["coin_chest", "E", 9.4, 0], ["coin_chest", "E", 18.4, 0], ["weigh_scales", "E", 21.6, 0], ["ledger_stack", "E", 26.8, 0],
		["chequer", "F", 32.0, 13.0], ["chequer", "F", 7.2, 15.5, {"turn": 90}], ["papers", "F", 9.0, 10.0], ["papers", "F", 28.0, 14.0], ["papers", "F", 34.0, 24.0, {"turn": 70}], ["papers", "F", 22.0, 24.6, {"turn": 140}], ["papers", "F", 5.0, 21.0, {"turn": 210}],
	],
	"N3": [
		["rails", "F", 15.0, 28.0, {"turn": 90}], ["rails", "F", 15.0, 24.0, {"turn": 90}], ["rails", "F", 15.0, 20.0, {"turn": 90}], ["rails", "F", 15.0, 16.0, {"turn": 90}], ["rails", "F", 15.0, 12.0, {"turn": 90}], ["rails", "F", 15.0, 8.0, {"turn": 90}], ["rails", "F", 15.0, 4.0, {"turn": 90}],
		["rails", "F", 19.0, 14.0], ["rails", "F", 23.0, 14.0], ["rails", "F", 27.0, 14.0], ["rails", "F", 31.0, 14.0], ["rails", "F", 35.0, 14.0], ["rails", "F", 39.0, 14.0],
		["bay_marks", "F", 21.5, 21.6], ["bay_marks", "F", 28.0, 21.6], ["bay_marks", "F", 34.5, 21.6], ["bay_marks", "F", 21.5, 7.0], ["bay_marks", "F", 28.0, 7.0], ["bay_marks", "F", 34.5, 7.0], ["bay_marks", "F", 7.0, 8.0, {"turn": 90}], ["bay_marks", "F", 7.0, 20.0, {"turn": 90}],
		["tax_chests", "W", 5.0, 0], ["barrels_a", "W", 11.0, 0], ["crates_a", "W", 16.6, 0], ["tax_chests", "W", 23.0, 0], ["sacks_a", "W", 27.6, 0],
		["barrels_a", "S", 4.0, 0], ["crates_a", "S", 21.0, 0], ["barrels_a", "S", 26.0, 0], ["tax_chests", "S", 32.0, 0], ["sacks_a", "S", 38.0, 0],
		["weigh_scales", "N", 27.6, 0], ["weigh_scales", "E", 17.0, 0], ["desk_tall", "E", 24.0, 0], ["desk_tall", "E", 20.6, 0], ["ledger_stack", "E", 27.4, 0],
		["papers", "F", 36.0, 22.6], ["lamp_wall", "N", 8.0, 0, {"off": 0.02}], ["lamp_wall", "N", 33.4, 0, {"off": 0.02}], ["lamp_wall", "E", 7.6, 0, {"off": 0.02}], ["lamp_wall", "E", 15.0, 0, {"off": 0.02}],
	],
	"NB": [
		["seal_floor", "F", 18.0, 18.0], ["hall_bench", "N", 18.0, 0, {"off": 0.22}],
		["tax_chests", "N", 6.0, 0], ["tax_chests", "N", 30.0, 0], ["ledger_stack", "N", 10.0, 0], ["ledger_stack", "N", 25.6, 0],
		["desk_tall", "E", 6.0, 0], ["ledger_stack", "E", 9.6, 0], ["desk_tall", "E", 18.0, 0], ["coin_chest", "E", 22.0, 0], ["weigh_scales", "E", 30.0, 0],
		["queue_rope", "S", 5.0, 0, {"off": 0.4}], ["queue_rope", "S", 10.0, 0, {"off": 0.4}], ["queue_rope", "S", 26.0, 0, {"off": 0.4}], ["queue_rope", "S", 31.0, 0, {"off": 0.4}],
		["coin_chest", "W", 6.0, 0], ["tax_chests", "W", 13.0, 0], ["ledger_stack", "W", 18.0, 0], ["coin_chest", "W", 24.0, 0], ["tax_chests", "W", 30.0, 0],
		["carpet", "F", 18.0, 32.6, {"turn": 90}], ["carpet", "F", 18.0, 28.6, {"turn": 90}], ["papers", "F", 18.0, 3.4], ["papers", "F", 28.0, 12.0, {"turn": 60}],
	],
	"A2": [
		["rope_line", "F", 2.0, 3.4], ["rope_line", "F", 6.0, 3.4], ["rope_line", "F", 10.0, 3.4], ["rope_line", "F", 14.0, 3.4], ["rope_line", "F", 18.0, 3.4], ["rope_line", "F", 22.0, 3.4], ["rope_line", "F", 26.0, 3.4], ["rope_line", "F", 30.0, 3.4], ["rope_line", "F", 34.0, 3.4],
		["hemp", "S", 5.0, 0], ["coil", "F", 9.0, 9.4], ["barrels_a", "S", 12.0, 0], ["hemp", "S", 18.0, 0], ["coil", "F", 22.0, 9.4], ["coil", "F", 23.0, 9.4], ["hemp", "S", 27.6, 0], ["crates_a", "S", 33.4, 0],
		["rope_spinner", "N", 1.5, 0, {"off": 0.3}], ["rope_spinner", "N", 36.4, 0, {"off": 0.3}], ["lamp_wall", "N", 9.5, 0, {"off": -0.1}], ["lamp_wall", "N", 19.0, 0, {"off": -0.1}], ["lamp_wall", "N", 28.5, 0, {"off": -0.1}],
		["shavings", "F", 20.0, 7.0], ["weed_patch", "F", 30.0, 7.4],
	],
	"E3": [
		["saw_pit", "F", 8.0, 25.6], ["sawdust", "F", 13.4, 22.0], ["sawdust", "F", 5.0, 20.0, {"turn": 60}], ["sawdust", "F", 18.0, 9.0], ["sawdust", "F", 24.0, 16.0, {"turn": 130}], ["shavings", "F", 11.0, 12.0], ["shavings", "F", 21.0, 21.0], ["shavings", "F", 25.0, 6.0],
		["log_low", "W", 14.0, 0], ["dust_heap", "W", 20.0, 0], ["log_low", "W", 28.0, 0], ["dust_heap", "S", 3.0, 0], ["log_low", "S", 13.0, 0], ["crates_a", "S", 18.0, 0], ["barrels_a", "S", 28.0, 0],
		["planks_lean", "N", 10.0, 0], ["dust_heap", "N", 5.0, 0], ["planks_lean", "E", 15.0, 0], ["dust_heap", "E", 7.0, 0], ["dust_heap", "E", 27.0, 0],
		["lamp_wall", "N", 24.0, 0, {"off": 0.0}], ["lamp_wall", "E", 13.0, 0, {"off": 0.0}], ["lamp_wall", "E", 25.6, 0, {"off": 0.0}],
	],
	"EB": [
		["slip", "F", 3.67, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 9.80, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 15.93, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 22.07, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 28.20, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 34.33, 7.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}],
		["slip", "F", 3.67, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 9.80, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 15.93, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 22.07, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 28.20, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 34.33, 16.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}],
		["slip", "F", 3.67, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 9.80, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 15.93, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 22.07, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 28.20, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}], ["slip", "F", 34.33, 25.0, {"turn": 90, "grow": Vector3(1, 1, 1.0222)}],
		["tar_pot", "S", 3.0, 0], ["log_low", "S", 11.0, 0], ["tar_pot", "S", 36.0, 0], ["anchors", "E", 8.0, 0], ["planks_lean", "E", 20.0, 0], ["anchors", "E", 30.0, 0],
		["log_low", "W", 6.0, 0], ["tar_pot", "W", 12.0, 0], ["dust_heap", "W", 18.0, 0], ["log_low", "W", 25.0, 0], ["barrels_a", "W", 32.0, 0], ["coil", "F", 0.7, 21.6], ["coil", "F", 13.0, 35.2],
		["lamp_wall", "N", 13.0, 0, {"off": 0.0}], ["lamp_wall", "N", 25.0, 0, {"off": 0.0}], ["lamp_wall", "E", 4.0, 0, {"off": 0.0}], ["lamp_wall", "E", 25.0, 0, {"off": 0.0}],
	],
	"E2": [
		["log_low", "S", 4.0, 0], ["log_low", "S", 10.0, 0], ["crates_a", "S", 16.0, 0], ["log_low", "S", 22.0, 0], ["dust_heap", "S", 27.0, 0],
		["log_low", "W", 14.0, 0], ["dust_heap", "W", 19.0, 0], ["log_low", "W", 25.0, 0], ["planks_lean", "N", 18.0, 0], ["planks_lean", "E", 14.0, 0],
		["sawdust", "F", 10.0, 19.0], ["sawdust", "F", 21.0, 8.0, {"turn": 40}], ["shavings", "F", 16.0, 14.0], ["shavings", "F", 6.0, 10.0], ["floor_planks", "F", 22.0, 24.4, {"turn": 30}], ["floor_planks", "F", 6.4, 24.0, {"turn": -20}],
		["lamp_wall", "N", 8.0, 0, {"off": 0.1}], ["lamp_wall", "E", 13.0, 0, {"off": 0.1}], ["lamp_wall", "E", 24.0, 0, {"off": 0.1}],
	],
	"E1": [
		["keel_track", "F", 6.0, 13.0], ["keel_track", "F", 10.0, 13.0], ["keel_track", "F", 14.0, 13.0], ["keel_track", "F", 18.0, 13.0], ["keel_track", "F", 22.0, 13.0], ["keel_track", "F", 26.0, 13.0],
		["tar_pot", "N", 8.4, 0], ["anchors", "N", 12.8, 0], ["tar_pot", "N", 21.0, 0], ["planks_lean", "N", 26.8, 0],
		["log_low", "S", 5.0, 0], ["tar_pot", "S", 11.0, 0], ["barrels_a", "S", 16.0, 0], ["log_low", "S", 22.0, 0], ["crates_a", "S", 29.0, 0],
		["barrels_a", "W", 12.0, 0], ["log_low", "W", 18.0, 0], ["tar_pot", "W", 24.0, 0], ["anchors", "E", 14.0, 0], ["dust_heap", "E", 21.0, 0],
		["shavings", "F", 9.0, 7.0], ["shavings", "F", 24.0, 20.0], ["sawdust", "F", 28.0, 8.6], ["weed_patch", "F", 5.0, 21.0], ["coil", "F", 13.4, 27.3],
		["lamp_wall", "N", 17.0, 0], ["lamp_wall", "E", 18.0, 0], ["lamp_wall", "N", 29.6, 0],
	],
	"M": [
		["pier_deck", "F", 6.0, 6.0], ["pier_deck", "F", 10.0, 6.0], ["pier_deck", "F", 14.0, 6.0], ["pier_deck", "F", 18.0, 6.0], ["pier_deck", "F", 22.0, 6.0], ["pier_deck", "F", 26.0, 6.0], ["pier_deck", "F", 30.0, 6.0], ["pier_deck", "F", 34.0, 6.0], ["pier_deck", "F", 38.0, 6.0], ["pier_deck", "F", 42.0, 6.0], ["pier_deck", "F", 46.0, 6.0], ["pier_deck", "F", 50.0, 6.0], ["pier_deck", "F", 54.0, 6.0], ["pier_deck", "F", 58.0, 6.0], ["pier_deck", "F", 62.0, 6.0],
		["post_wood", "N", 12.0, 0], ["post_wood", "N", 26.0, 0], ["post_wood", "N", 40.0, 0], ["post_wood", "N", 54.0, 0],
		["life_ring", "N", 19.0, 0, {"off": 0.06}], ["life_ring", "N", 47.0, 0, {"off": 0.06}],
		["bollard", "S", 8.0, 0], ["bollard", "S", 24.0, 0], ["bollard", "S", 40.0, 0], ["bollard", "S", 56.0, 0], ["coil", "F", 25.2, 11.3], ["coil", "F", 57.0, 11.3], ["coil", "F", 16.4, 0.7],
		["crab_pots", "S", 15.0, 0], ["net_heap", "S", 33.0, 0], ["crates_a", "S", 48.4, 0], ["barrels_a", "N", 33.0, 0], ["crab_pots", "N", 61.0, 0], ["tide_board", "W", 6.0, 0, {"off": 0.12}],
		["gull_sits", "S", 12.0, 0, {"y": 1.36, "turn": 170}], ["gull_sits", "S", 29.0, 0, {"y": 1.36, "turn": 200}], ["gull_sits", "S", 44.6, 0, {"y": 1.36, "turn": 150}],
	],
	"F": [
		["light_floor", "F", 17.0, 14.0], ["life_ring", "N", 10.0, 0, {"off": 0.12}], ["bollard", "W", 24.0, 0], ["bollard", "S", 5.0, 0], ["bollard", "S", 29.0, 0],
		["weed_patch", "F", 5.0, 20.0], ["weed_patch", "F", 27.0, 5.0], ["weed_patch", "F", 30.0, 22.0], ["weed_patch", "F", 10.0, 25.0], ["coil", "F", 0.7, 23.0], ["anchors", "E", 6.0, 0], ["net_heap", "N", 28.0, 0],
		["gull_sits", "S", 10.0, 0, {"y": 1.34, "turn": 170}], ["gull_sits", "S", 24.0, 0, {"y": 1.34, "turn": 190}],
	],
}

## What is out in the harbour: whose room it is drawn with, the piece, where, its turn and its size.
const SEA := [
	["S", "sea_stair", 100.0, 148.6, 0], ["S", "mooring", 96.6, 151.0, 0], ["S", "rowboat", 103.6, 151.6, 12], ["S", "smack", 90.2, 151.4, 24],
	["H", "rowboat", 85.0, 131.2, 8], ["H", "smack", 77.0, 117.0, 88, 0.8], ["H", "mooring", 78.4, 110.0, 0], ["H", "piles", 88.6, 131.8, 20],
	["M", "buoy", 122.0, 152.0, 0], ["S", "wreck", 78.0, 148.0, 30], ["S", "sunk_church", 112.0, 164.0, 20],
	["W1", "smack", 50.0, 131.0, 6], ["W1", "rowboat", 62.0, 129.6, -8], ["W1", "mooring", 56.0, 129.4, 0], ["A1", "sunk_church", 52.0, 80.0, 40], ["A1", "smack", 66.0, 70.6, 4],
	["WB", "wreck", -8.0, 30.0, 75], ["W3", "smack", -1.0, 74.0, 92], ["W2", "rowboat", 0.4, 108.0, 80],
	["N2", "smack", 72.0, 38.0, 86], ["N3", "rowboat", 74.6, 2.0, 84], ["NB", "sunk_church", 66.0, -40.0, 15], ["A2", "sunk_church", 140.0, 78.0, -30],
	["E1", "smack", 140.0, 130.2, 4, 0.9], ["E1", "rowboat", 131.0, 129.4, 10], ["A2", "rowboat", 146.0, 70.0, 6],
	["EB", "great_hull", 205.6, 30.0, -90], ["EB", "ship_ribs", 178.0, 4.6, 82], ["E2", "derrick", 201.6, 110.0, -140],
	["M", "smack", 134.0, 150.0, -6], ["M", "wreck", 158.0, 156.0, 10], ["M", "buoy", 146.0, 153.0, 40], ["M", "buoy", 171.0, 151.0, 80], ["M", "rowboat", 150.4, 149.0, 5],
	["F", "lighthouse", 222.8, 127.0, 0], ["F", "buoy", 196.0, 168.0, 0], ["F", "wreck", 178.0, 172.0, -35], ["F", "abbey_far", 212.0, 178.0, 35],
]

## How much room each needs, in metres from its middle, so that nothing is drowned on top of it.
const WIDE := {"smack": 5.0, "wreck": 7.0, "sunk_church": 6.0, "rowboat": 2.5, "mooring": 1.5, "buoy": 2.0, "sea_stair": 3.5, "piles": 2.5, "great_hull": 11.0, "ship_ribs": 7.0, "derrick": 3.5, "lighthouse": 7.0, "abbey_far": 7.0}

## What the harbour is filled with: the piece, the room it needs, how tall it stands, and how common.
const DROWNED := [["sunk_house_a", 4.2, 2.4, 3], ["sunk_house_b", 4.6, 2.0, 3], ["sunk_house_c", 4.8, 1.2, 3], ["masts", 4.0, 4.0, 2], ["piles", 2.4, 1.0, 5], ["rocks", 2.4, 0.4, 3], ["rowboat", 2.4, 0.2, 1], ["wreck", 7.0, 2.6, 1]]

## Lamps that pieces carry: where, how far the light reaches, how strong, its colour, its halo.
const LIGHTS := {
	"post_stone": [[Vector3(0, 2.05, 0), 7.5, 0.95]],
	"post_wood": [[Vector3(0, 2.0, 0.66), 6.5, 0.9]],
	"lamp_wall": [[Vector3(0, 2.15, 0.48), 6.0, 0.8]],
	"house_plaster": [[Vector3(0.98, 1.7, 1.1), 3.8, 0.55, Color("f2b24c"), 0.0], [Vector3(-1.42, 2.3, 0.35), 4.5, 0.6]],
	"house_tall": [[Vector3(-1.05, 1.5, 1.1), 3.8, 0.55, Color("f2b24c"), 0.0]],
	"house_gable": [[Vector3(-0.95, 1.6, 1.1), 3.8, 0.55, Color("f2b24c"), 0.0]],
	"stall_fish": [[Vector3(1.35, 1.9, 0.5), 6.0, 0.85, Color("f2b24c"), 0.0], [Vector3(1.35, 1.95, -0.5), 0.0, 0.0, Color("f2b24c"), 1.0]],
	"stall_crab": [[Vector3(-0.3, 1.9, 0.5), 6.0, 0.85, Color("f2b24c"), 0.0], [Vector3(-0.3, 1.95, -0.55), 0.0, 0.0, Color("f2b24c"), 1.0]],
	"stall_eel": [[Vector3(0, 1.9, 0.5), 6.0, 0.85, Color("f2b24c"), 0.0], [Vector3(0, 1.95, -0.45), 0.0, 0.0, Color("f2b24c"), 1.0]],
	"pillar_cross": [[Vector3(0, 2.2, 0), 9.0, 1.0, Color("f2b24c"), 0.0], [Vector3(0.55, 2.2, 0.55), 0.0, 0.0], [Vector3(-0.55, 2.2, 0.55), 0.0, 0.0], [Vector3(0.55, 2.2, -0.55), 0.0, 0.0], [Vector3(-0.55, 2.2, -0.55), 0.0, 0.0]],
	"shed_loft": [[Vector3(1.0, 1.5, 1.1), 3.8, 0.5, Color("f2b24c"), 0.0]],
	"shed_salt": [[Vector3(0.9, 2.2, 0.4), 6.0, 0.8, Color("f2b24c"), 0.0], [Vector3(0.9, 2.2, -0.3), 0.0, 0.0]],
	"smoke_oven": [[Vector3(0, 0.7, 1.2), 7.0, 1.0, Color("ff7a32"), 0.0], [Vector3(-0.82, 0.6, 0.25), 0.0, 0.0, Color("ff6a2a"), 1.1], [Vector3(0.82, 0.6, 0.25), 0.0, 0.0, Color("ff6a2a"), 1.1]],
	"wall_vats": [[Vector3(0, 2.3, 0.3), 6.0, 0.8, Color("f2b24c"), 0.0], [Vector3(0, 2.4, -0.2), 0.0, 0.0]],
	"ash_grate": [[Vector3(0, 0.1, 0), 2.6, 0.42, Color("ff7a32"), 0.0]],
	"hask_bower": [[Vector3(-2.2, 2.2, 0.9), 6.0, 0.7, Color("5fe3d0"), 0.0], [Vector3(2.2, 2.2, 0.9), 6.0, 0.7, Color("5fe3d0"), 0.0], [Vector3(-2.2, 2.4, 0.35), 0.0, 0.0, Color("5fe3d0"), 1.2], [Vector3(2.2, 2.4, 0.35), 0.0, 0.0, Color("5fe3d0"), 1.2]],
	"tenement": [[Vector3(0.75, 1.4, 1.1), 3.8, 0.5, Color("f2b24c"), 0.0]],
	"shop_candle": [[Vector3(-0.62, 1.3, 1.3), 5.6, 0.95, Color("ffbe5c"), 0.0], [Vector3(-0.62, 1.4, 0.35), 0.0, 0.0, Color("ffb04a"), 1.5]],
	"shop_chandler": [[Vector3(0, 1.9, 0.5), 6.0, 0.8, Color("f2b24c"), 0.0], [Vector3(0, 1.95, -0.5), 0.0, 0.0, Color("f2b24c"), 1.0]],
	"house_stone": [[Vector3(-1.38, 1.6, 1.1), 3.6, 0.45, Color("f2b24c"), 0.0]],
	"pillar_well": [[Vector3(-0.35, 2.4, 0.1), 7.0, 0.8]],
	"desk_tall": [[Vector3(-0.5, 1.45, -0.05), 3.4, 0.6, Color("ffbe5c"), 0.55]],
	"ledger_stack": [[Vector3(0.62, 0.55, 0.05), 1.8, 0.35, Color("ffbe5c"), 0.4]],
	"count_window": [[Vector3(0, 2.2, 0.6), 5.4, 0.65, Color("f2b24c"), 0.0], [Vector3(0, 2.2, 0.14), 0.0, 0.0]],
	"pillar_ledger": [[Vector3(0, 1.5, 0), 6.5, 0.9, Color("ffbe5c"), 0.0], [Vector3(-0.8, 1.45, 0.2), 0.0, 0.0, Color("ffbe5c"), 0.6], [Vector3(0.45, 1.45, 0.7), 0.0, 0.0, Color("ffbe5c"), 0.6]],
	"hall_bench": [[Vector3(-2.8, 2.0, 1.0), 6.5, 0.85, Color("ffbe5c"), 0.0], [Vector3(2.8, 2.0, 1.0), 6.5, 0.85, Color("ffbe5c"), 0.0], [Vector3(-2.8, 2.1, 0.2), 0.0, 0.0, Color("ffbe5c"), 1.0], [Vector3(2.8, 2.1, 0.2), 0.0, 0.0, Color("ffbe5c"), 1.0]],
	"shed_boat": [[Vector3(-1.1, 2.3, 0.5), 6.0, 0.8, Color("f2b24c"), 0.0], [Vector3(-1.1, 2.4, -0.4), 0.0, 0.0]],
	"shed_forge": [[Vector3(-0.6, 1.2, 0.8), 6.0, 0.9, Color("ff7a32"), 0.0], [Vector3(-0.6, 1.1, -1.0), 0.0, 0.0, Color("ff6a2a"), 1.6]],
	"tar_pot": [[Vector3(0, 0.3, 0.1), 3.6, 0.75, Color("ff7a32"), 0.6]],
	"wall_saws": [[Vector3(1.2, 1.2, 0.6), 4.6, 0.7, Color("f2b24c"), 0.0], [Vector3(1.2, 1.1, 0.08), 0.0, 0.0, Color("f2b24c"), 0.8]],
	"dock_stair": [[Vector3(0.98, 1.8, 0.6), 6.0, 0.8, Color("f2b24c"), 0.0], [Vector3(0.98, 1.7, 0.12), 0.0, 0.0]],
	"derrick": [[Vector3(0.45, 2.1, 0.2), 6.0, 0.7]],
	"lighthouse": [[Vector3(0, 14.3, 0), 0.0, 0.0, Color("fff0c8"), 4.2], [Vector3(-3, 1.6, 4.6), 9.0, 0.8, Color("ffe2a0"), 0.0]],
	"mooring": [[Vector3(0.36, 0.8, 0.3), 5.0, 0.7]],
	"smack": [[Vector3(0.62, 1.4, 0.2), 6.0, 0.7]],
	"buoy": [[Vector3(0.2, 0.7, 0), 3.0, 0.4, Color("e2583c"), 0.8]],
}

## How tall a front is at each distance behind its face, so that none is put where it would hide floor.
const HEIGHTS := {
	"house_plaster": [[0.2, 3.3], [1.35, 4.9]],
	"house_blind": [[0.2, 3.5], [1.35, 5.0]],
	"house_gable": [[0.0, 5.5], [2.8, 5.5]],
	"stall_fish": [[0.2, 3.1], [1.3, 4.2]],
	"stall_crab": [[0.2, 3.1], [1.3, 4.2]],
	"stall_eel": [[0.2, 3.1], [1.3, 4.2]],
	"shed_net": [[0.2, 3.1], [1.35, 4.7]],
	"shed_loft": [[0.2, 4.9], [1.4, 6.4]],
	"shed_salt": [[0.2, 3.0], [1.3, 4.2]],
	"smoke_wall": [[0.2, 4.3]],
	"smoke_oven": [[0.6, 5.8]],
	"wall_vats": [[0.2, 3.2], [2.3, 3.6]],
	"loft_wall": [[0.2, 5.0]],
	"loft_window": [[0.2, 5.0]],
	"tenement": [[0.0, 7.2], [1.2, 9.0]],
	"shop_candle": [[0.0, 4.9], [1.5, 6.4]],
	"shop_chandler": [[0.2, 3.1], [1.3, 4.3]],
	"house_stone": [[0.0, 5.6], [1.5, 7.0]],
	"count_wall": [[0.2, 4.3]],
	"count_window": [[0.2, 4.3]],
	"strongroom": [[0.2, 4.3]],
	"store_wall": [[0.3, 4.1], [1.0, 4.1]],
	"store_shelves": [[0.2, 4.3], [0.9, 4.2]],
	"hall_wall": [[0.2, 5.6]],
	"hall_banner": [[0.2, 5.6]],
	"rope_shed": [[0.0, 3.2], [2.0, 4.2]],
	"shed_boat": [[0.2, 3.3], [1.35, 4.7]],
	"shed_forge": [[0.2, 3.4], [1.3, 5.6]],
	"wall_logs": [[0.2, 3.2], [2.0, 3.0]],
	"wall_planks": [[0.2, 3.2], [1.9, 3.1]],
	"wall_saws": [[0.2, 3.7]],
	"dock_wall": [[0.2, 1.8], [1.1, 3.8]],
	"dock_stair": [[0.2, 1.8], [1.1, 3.8]],
	"wall_sea": [[0.3, 3.3]],
	"house_tall": [[0.0, 5.4], [1.4, 7.2]],
}

## Pieces that throw no shade worth painting.
const NO_SHADE := {"chequer": true, "bay_marks": true, "floor_planks": true, "drain": true, "weed_patch": true, "quay_stone": true, "quay_ladder": true, "quay_chain": true, "quay_pile": true, "coil": true, "gutter": true, "fish_spill": true, "mosaic": true, "gull_sits": true, "bunting": true, "sea_stair": true, "quay_rock": true, "net_spread": true, "salt_pan": true, "ash_grate": true, "web_floor": true, "paving_cross": true, "carpet": true, "papers": true, "rails": true, "seal_floor": true, "rope_line": true, "keel_track": true, "shavings": true, "sawdust": true, "saw_pit": true, "slip": true, "pier_deck": true, "light_floor": true, "washing": true, "life_ring": true}

## What each pillar is, in the order of Levels.TOLL_PILLARS, and how far it is turned.
const PILLARS := [
	["pillar_loft", 0], ["pillar_loft", 40], ["pillar_loft", 80], ["pillar_loft", 20],
	["pillar_marble", 0], ["pillar_marble", 0], ["pillar_marble", 0], ["pillar_marble", 0],
	["pillar_shore", 0], ["pillar_shore", 0], ["pillar_shore", 0], ["pillar_shore", 0],
	["pillar_pier", 0], ["pillar_pier", 50], ["pillar_pier", 100], ["pillar_pier", 160],
	["pillar_cross", 0], ["pillar_fish", 0], ["pillar_well", -30], ["pillar_ledger", 0], ["pillar_casks", 0], ["pillar_saw", -35], ["pillar_timber", 0], ["pillar_keel", 0], ["pillar_drum", 0],
]


## How a room is built: its floor, its walls and the fronts along them.
func style(_def: LevelDef, room: int) -> Dictionary:
	var own: Dictionary = STYLES[Levels.TOLL_ROOMS[room][0]]
	return own.merged(STYLES[own.like]) if own.has("like") else own


func lamp_spot(_town: Town, lamp: Dictionary) -> Vector3:
	return lamp.pos


# The Mole's gate has opened: its leaves stand back against the wall.
func gate_opens(town: Town) -> void:
	var gate: Rect2 = town.def.doors[town.def.gates[0].door].rect
	var leaves := town.single("mole_gate_open")
	if leaves:
		town.add_child(leaves)
		leaves.position = Vector3(gate.get_center().x, 0, gate.get_center().y)


## Where gulls go round: over open water, beside the quays.
func gulls(town: Town) -> Array[Vector3]:
	var out: Array[Vector3] = []
	for key: String in ["S", "S", "H", "W1", "W2", "A1", "N1", "NB", "E2", "M", "M", "M", "F", "F", "F", "EB"]:
		var r := town.room(key)
		out.append(Vector3(r.end.x + 5.0 if out.size() % 3 else r.position.x - 5.0, 6.5 + out.size() % 4, r.end.y + 6.0))
	return out


# Puts down everything in FURNITURE and SEA, then fills the rest of the harbour with what drowned.
func furnish(town: Town) -> void:
	for key: String in FURNITURE:
		town.in_room(key)
		var r := town.room(key)
		for item: Array in FURNITURE[key]:
			var more: Dictionary = item[4] if item.size() > 4 else {}
			var off: float = more.get("off", REACH.get(item[0], 0.32))
			var at := Vector3.ZERO
			var turn := 0.0
			match item[1]:
				"N": at = Vector3(r.position.x + item[2], 0, r.position.y + off)
				"E": at = Vector3(r.end.x - off, 0, r.position.y + item[2])
				"S": at = Vector3(r.position.x + item[2], 0, r.end.y - off)
				"W": at = Vector3(r.position.x + off, 0, r.position.y + item[2])
				_: at = Vector3(r.position.x + item[2], 0, r.position.y + item[3])
			turn = Town.TURN.get(item[1], 0.0) + more.get("turn", 0.0)
			at.y = more.get("y", 0.0)
			town.put(item[0], at, turn, more.get("tint", Color.WHITE), Vector3.ONE * more.get("size", 1.0) * more.get("grow", Vector3.ONE))
	for item: Array in SEA:
		town.in_room(item[0])
		town.put(item[1], Vector3(item[2], 0, item[3]), item[4], Color.WHITE, Vector3.ONE * (item[5] if item.size() > 5 else 1.0))
		town.taken.append(Vector3(item[2], WIDE.get(item[1], 3.0), item[3]))
	town.drown()
