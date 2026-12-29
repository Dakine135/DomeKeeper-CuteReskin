extends RefCounted
# A theme for every layer of rock. The game says where rock is, how hard it is and what is
# damaged; the pattern, the topping on tunnel floors and the crumbs come from here.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")
const SIZE := 72 # a pattern repeats after this many pixels

# body: stones and the gaps between them. top: topping, light to dark. drip: how far it runs down.
# behind: the wall seen in dug-out tunnels. bits: [picture, how many, colours for its letters].
const THEMES := [
	{ # meadow: always the first layer
		"body": ["a9744d", "8f5e40"], "top": ["c6f47a", "7fd452", "4aa648"], "drip": [3, 7], "behind": "5a3a3c",
		"bits": [
			["mushroom", 3, {"a": "ff6b6b", "b": "ffffff", "c": "ffe9cf"}], ["carrot", 2, {"a": "ff9d3c", "b": "e8792a", "c": "7fd452"}],
			["worm", 2, {"a": "ff9fb0", "b": "5b2b3a"}], ["ladybug", 2, {"a": "ff5252", "b": "3d2030", "c": "ffffff"}],
			["pebble", 8, {"a": "d8b28c", "b": "bb9069"}], ["seed", 10, {"a": "c99467"}],
		],
	},
	{ # strawberry cake
		"body": ["f9b4c2", "ea96aa"], "top": ["ffffff", "fff2e2", "eccdc6"], "drip": [3, 10], "behind": "7a3f56",
		"bits": [
			["strawberry", 4, {"a": "ff4d63", "b": "ffd98a", "c": "63c45a"}], ["cherry", 3, {"a": "d9264a", "b": "ffc4cf", "c": "6fae4c"}],
			["sprinkle", 7, {"a": "6fd0ff"}], ["sprinkle2", 7, {"a": "fff07a"}], ["sprinkle", 6, {"a": "ffffff"}], ["sprinkle2", 6, {"a": "b98cff"}],
		],
	},
	{ # candy shop, with candy cane floors
		"body": ["b4ecd6", "93d9c0"], "top": ["ffffff", "ff5d78", "c93a5e"], "drip": [4, 4], "stripes": true, "behind": "2d5f63",
		"bits": [
			["peppermint", 3, {"a": "ffffff", "b": "ff5d78"}], ["wrapped", 3, {"a": "c08cff", "b": "e2c8ff"}], ["wrapped", 2, {"a": "ff9d3c", "b": "ffd9a0"}],
			["gumdrop", 3, {"a": "ff7fc0", "b": "ffc4e4"}], ["gumdrop", 2, {"a": "6fb8ff", "b": "c8e6ff"}], ["lollipop", 3, {"a": "ffe066", "b": "ff8f5a", "c": "ffffff"}],
			["bean", 5, {"a": "ff8f5a"}], ["bean", 5, {"a": "a97bff"}],
		],
	},
	{ # under the sea, with sandy floors
		"body": ["7fc3ea", "69aedb"], "top": ["fff6d0", "f6dd9c", "dcb876"], "drip": [2, 6], "behind": "234a75",
		"bits": [
			["fish", 3, {"a": "ff9a4d", "b": "ffffff", "c": "2b3a66"}], ["starfish", 3, {"a": "ff8a80", "b": "ffc4b8"}],
			["shell", 3, {"a": "ffd9e8", "b": "f49ac1"}], ["bubble", 6, {"a": "d8f4ff"}], ["bubble2", 8, {"a": "d8f4ff"}], ["weed", 3, {"a": "4fc79a"}],
		],
	},
	{ # night sky, with cloud floors
		"body": ["9c89dd", "8674c9"], "top": ["ffffff", "ebe5ff", "c9bff5"], "drip": [4, 8], "puffs": true, "behind": "352a66",
		"bits": [
			["moon", 2, {"a": "fff3b0", "b": "ffd966"}], ["star", 4, {"a": "fff07a"}], ["planet", 2, {"a": "ff9fce", "b": "ffd1e8", "c": "9ff0e0"}],
			["twinkle", 6, {"a": "ffffff"}], ["dot", 12, {"a": "e6dcff"}], ["cloud", 3, {"a": "ffffff", "b": "d9d0fa"}],
		],
	},
	{ # chocolate, with mint ice cream floors
		"body": ["93604a", "7b4c39"], "top": ["e2fff0", "a8f0cc", "72cfa6"], "drip": [3, 10], "behind": "4b2c33",
		"bits": [
			["cookie", 3, {"a": "e8b878", "b": "6a3c28"}], ["marshmallow", 4, {"a": "ffffff", "b": "f3d6de"}], ["wafer", 3, {"a": "f2c27c", "b": "cf9450"}],
			["chip", 10, {"a": "55301f", "b": "b07a5c"}], ["sprinkle", 5, {"a": "ff9ccb"}], ["sprinkle2", 5, {"a": "a8f0cc"}],
		],
	},
]

const BITS := {
	"mushroom": ["..aaa..", ".abaaa.", "aaaabaa", "abaaaaa", "..ccc..", "..ccc.."],
	"carrot": [".c.c.", "..c..", ".aaa.", ".aab.", ".aab.", "..a..", "..a.."],
	"worm": [".aa....", "aaba...", "a..a..a", "...aaaa", "....aa."],
	"ladybug": ["..bb..", ".aaba.", "abaaba", "aabaaa", ".aaba."],
	"pebble": [".aaa", "aaab", ".bb."],
	"seed": ["aa"],
	"strawberry": ["..ccc..", ".aacaa.", "aabaaba", "aaaaaaa", ".abaab.", "..aaa..", "...a..."],
	"cherry": ["...cc.", "..c.c.", ".c...c", "aa..aa", "aba.ab", "aaa.aa"],
	"sprinkle": ["aaa"],
	"sprinkle2": ["..a", ".a.", "a.."],
	"peppermint": ["..abb..", ".aabba.", "bbaabaa", "bbbaaab", "aabaabb", ".abbaa.", "..bba.."],
	"wrapped": ["b..aaa..b", "bbabaaabb", "bbaabaabb", "b..aaa..b"],
	"gumdrop": ["..aa..", ".abaa.", ".baaa.", "aaaaaa", "aaaaaa"],
	"lollipop": [".aaa.", "abbba", "abaaa", "abbba", ".aaa.", "..c..", "..c..", "..c.."],
	"bean": [".aa", "aaa", "aa."],
	"fish": ["..aaa..a", ".abaabaa", "acbaabaa", ".aaaab.a", "..aaa..."],
	"starfish": ["...a...", "...a...", "aababaa", ".abbba.", "..aba..", ".aa.aa.", ".a...a."],
	"shell": ["..aba..", ".ababa.", "ababaab", "ababaab", ".ababa.", "..bbb.."],
	"bubble": [".aa.", "a..a", "a..a", ".aa."],
	"bubble2": [".a.", "a.a", ".a."],
	"weed": ["a..", ".a.", "a..", ".a.", "a.a", ".a.", "a.."],
	"moon": ["..aaa.", ".aab..", "aab...", "aab...", "aab...", ".aab..", "..aaa."],
	"star": ["...a...", "...a...", "aaaaaaa", ".aaaaa.", "..aaa..", ".aa.aa.", ".a...a."],
	"planet": ["...aaa...", "..abaaa..", "c.baaaa.c", ".cccccccc", "..aaaaa..", "...aaa..."],
	"twinkle": [".a.", "aaa", ".a."],
	"dot": ["a"],
	"cloud": ["...aaa...", ".aaaaaaa.", "aaaaaaaaa", ".bbbbbbb."],
	"cookie": ["..aaa..", ".abaaa.", "aaaabaa", "abaaaaa", "aaabaaa", ".aaaba.", "..aaa.."],
	"marshmallow": [".aaaa.", "aaaaab", "aaaaab", "aaaabb", ".bbbb."],
	"wafer": ["aaaaaaa", "abababa", "aaaaaaa", "bbbbbbb"],
	"chip": [".b.", "aaa"],
}

# Added to the game's rock shader. Rock keeps the game's shape, fading and cracks.
const HEAD := "uniform sampler2D biome_color_map : filter_nearest;"
const SPOT := "// Background Gradient"
const GLOW := "COLOR.rgb += grad_color*1.5;"
const UNIFORMS := """
uniform sampler2D cute_layers : filter_nearest;
uniform sampler2D cute_tiles : filter_nearest;
uniform vec3 cute_body[12];
uniform vec3 cute_top[18];
"""
const CODE := """
	int cute = int(texture(cute_layers, displaced_bigger_uv).r * 255.0 + 0.5);
	ivec2 cute_px = ivec2(floor(UV * pixel_size)) % SIZE;
	vec4 cute_bit = texelFetch(cute_tiles, cute_px + ivec2(cute * SIZE, 0), 0);
	vec3 cute_rock = cute_body[cute * 2 + (stone_paint > 0.5 ? 0 : 1)];
	cute_rock = cute_bit.a > 0.5 ? cute_bit.rgb : cute_rock;
	cute_rock *= (mixed_falloff < shadow_pos_small) ? 0.72 : 1.0;
	// Thicker where the rock is harder, like the game's own edge.
	cute_rock = edge_line > 0.5 ? cute_top[cute * 3 + 2] : cute_rock;
	// The topping: how many pixels below a tunnel is this?
	int cute_deep = 99;
	for (int i = 1; i <= 12; i++) {
		if (texture(mask_map, displaced_uv - vec2(0.0, float(i) / pixel_size.y)).r > 1.0 - outline_pos) {
			cute_deep = i;
			break;
		}
	}
	vec4 cute_drip = texelFetch(cute_tiles, ivec2(cute_px.x + cute * SIZE, SIZE), 0);
	int cute_run = int(cute_drip.r * 255.0 + 0.5);
	if (cute_deep <= cute_run) {
		int shade = cute_deep == cute_run ? 2 : (cute_deep <= 2 ? 0 : 1);
		if (cute_drip.g > 0.5) {
			shade = cute_deep == cute_run ? 2 : ((cute_px.x + cute_deep) % 8 < 4 ? 0 : 1);
		}
		cute_rock = cute_top[cute * 3 + shade];
	}
	final_color = outline < 0.5 ? cute_rock : mix(cute_top[cute * 3], light_px.rgb, light_px.a * 0.4);
	stone_color_inv = cracks_info.r < 0.5 ? cute_rock * 0.5 : vec3(1.0);
	visible_area = max(visible_area, step(0.3, mixed_falloff) * tunnel_cutout);

	"""

var _tiles: ImageTexture
var _shader: Shader
var _behind: Shader
var _layers: Image
var _fade := 0.0
var _plain := [] # the game's own: both materials, both shaders, the fading
var _on := false


# Which theme the rock at this place has.
static func theme_of(biome: int) -> int:
	return 0 if biome <= 0 else 1 + (biome - 1) % (THEMES.size() - 1)


func switch(on: bool) -> void:
	_on = on
	var map = Level.map
	if not on:
		_undress(map if is_instance_valid(map) else null)
	elif is_instance_valid(map) and map.isMapReady():
		dress(map)


# The materials outlive the map, so this also counts for the next one.
func _undress(map: Node) -> void:
	if _plain.is_empty():
		return
	_plain[0].shader = _plain[2]
	_plain[1].shader = _plain[3]
	_plain[0].set_shader_parameter("grad_length", _plain[4])
	if map:
		_plain[1].set_shader_parameter("biome_color_map", map.biomeColorTexture)
	_fade = 0.0
	_plain = []


func dress(map: Node) -> void:
	if not _on:
		return
	var material: ShaderMaterial = map.fg_mat
	if not _shader:
		var code := material.shader.code
		if not code.contains(HEAD) or not code.contains(SPOT):
			push_warning("CuteTest: the game's rock shader has changed, the rock stays as it is")
			return
		_shader = Shader.new()
		_shader.code = code.replace(HEAD, HEAD + UNIFORMS).replace(SPOT, CODE.replace("SIZE", str(SIZE)) + SPOT)
		_tiles = ImageTexture.create_from_image(paint_tiles())
	var fade = material.get_shader_parameter("grad_length")
	if _plain.is_empty():
		_plain = [material, map.bg_mat, material.shader, map.bg_mat.shader, fade]
	material.shader = _shader
	# Unseen rock fades to black with depth. Let the plum last much longer.
	# The material outlives the map, so do not stretch it again and again.
	if fade and not is_equal_approx(fade, _fade):
		_plain[4] = fade
		_fade = fade * 5.0
		material.set_shader_parameter("grad_length", _fade)
	var size: Vector2i = map.biomeColorImage.get_size()
	_layers = Image.create(size.x, size.y, false, Image.FORMAT_RGB8)
	var behind := Image.create(size.x, size.y, false, Image.FORMAT_RGB8)
	for x in size.x:
		for y in size.y:
			# The same places as in the game's own picture of the layers.
			var theme := theme_of(map.tileData.get_biome(x - size.x / 2, y - 2))
			_layers.set_pixel(x, y, Color8(theme, 0, 0))
			behind.set_pixel(x, y, Color(THEMES[theme].behind))
	material.set_shader_parameter("cute_layers", ImageTexture.create_from_image(_layers))
	material.set_shader_parameter("cute_tiles", _tiles)
	material.set_shader_parameter("cute_body", _colours("body"))
	material.set_shader_parameter("cute_top", _colours("top"))
	# The plum glow near the surface would turn the first tunnels bright pink.
	if not _behind:
		_behind = Shader.new()
		_behind.code = map.bg_mat.shader.code.replace(GLOW, "COLOR.rgb += grad_color*0.35;")
	map.bg_mat.shader = _behind
	map.bg_mat.set_shader_parameter("biome_color_map", ImageTexture.create_from_image(behind))


static func _colours(part: String) -> PackedVector3Array:
	var all := PackedVector3Array()
	for theme in THEMES:
		for colour in theme[part]:
			var c := Color(colour)
			all.append(Vector3(c.r, c.g, c.b))
	return all


# All patterns side by side. The row below them says how far the topping runs down.
static func paint_tiles() -> Image:
	var image := Image.create(SIZE * THEMES.size(), SIZE + 1, false, Image.FORMAT_RGBA8)
	for i in THEMES.size():
		var theme: Dictionary = THEMES[i]
		var rng := RandomNumberGenerator.new()
		rng.seed = 7 + i
		var taken := []
		for bit in theme.bits:
			# A little of the rock's own colour, so nothing here looks like something to mine.
			var soft := {}
			for letter in bit[2]:
				soft[letter] = Color(bit[2][letter]).lerp(Color(theme.body[0]), 0.4)
			for n in bit[1]:
				_scatter(image, i * SIZE, BITS[bit[0]], soft, taken, rng)
		var x := 0
		while x < SIZE:
			var width := mini(rng.randi_range(3, 6), SIZE - x)
			if SIZE - x - width < 3:
				width = SIZE - x
			var deep := rng.randi_range(theme.drip[0], theme.drip[1])
			for k in width:
				# Rounded ends; clouds bulge more.
				var side := mini(k, width - 1 - k)
				var up: int = (2 - side if side < 2 else 0) if theme.has("puffs") else (1 if side == 0 else 0)
				if theme.drip[0] == theme.drip[1]:
					up = 0
				image.set_pixel(i * SIZE + x + k, SIZE, Color8(maxi(2, deep - up), 255 if theme.has("stripes") else 0, 0))
			x += width
	return image


# Puts a bit where there is room. It may run over the edge, to go on at the other side.
static func _scatter(image: Image, left: int, rows: Array, colours: Dictionary, taken: Array, rng: RandomNumberGenerator) -> void:
	var size: Vector2i = Paint.size_of(rows)
	for attempt in 60:
		var spot := Rect2i(Vector2i(rng.randi_range(0, SIZE - 1), rng.randi_range(0, SIZE - 1)), size)
		var wide := spot.grow(2)
		var free := true
		for dx in [-SIZE, 0, SIZE]:
			for dy in [-SIZE, 0, SIZE]:
				if taken.any(func(t): return t.intersects(Rect2i(wide.position + Vector2i(dx, dy), wide.size))):
					free = false
		if not free:
			continue
		taken.append(spot)
		for y in size.y:
			for x in size.x:
				if colours.has(rows[y][x]):
					image.set_pixel(left + posmod(spot.position.x + x, SIZE), posmod(spot.position.y + y, SIZE), colours[rows[y][x]])
		return


# Crumbs in the colours of the rock they come from.
func tint(particles: Node2D, property: String) -> void:
	var map = Level.map
	if not _on or not _layers or not is_instance_valid(map):
		return
	var theme: Dictionary = THEMES[theme_of(map.tileData.get_biomev(map.getTileCoord(particles.global_position)))]
	var choices := [theme.body[0], theme.body[0], theme.top[0], theme.top[1]]
	particles.set(property, Color(choices.pick_random()))
