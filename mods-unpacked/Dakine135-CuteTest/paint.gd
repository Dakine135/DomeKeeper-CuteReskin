extends RefCounted
# Own colours for own pictures, and the swapping of the game's pictures.
#
# Most of the game's pictures hold no real colours: red and blue say which slot of the world's 32x13
# palette to show. The slots below are empty in every palette and used by no picture of the game,
# so they can hold colours of our own.

const SLOTS := [
	[17, 0], [18, 0], [19, 0], [21, 0], [22, 0], [24, 0], [25, 0], [27, 0], [28, 0], [30, 0],
	[19, 1], [20, 1], [21, 1], [22, 1], [23, 1], [24, 1], [25, 1], [26, 1], [27, 1], [28, 1],
	[18, 2], [19, 2], [20, 2], [21, 2], [22, 2], [23, 2], [25, 2], [27, 2], [28, 2], [29, 2], [30, 2], [31, 2],
	[25, 3], [28, 3], [29, 3], [30, 3], [6, 9], [10, 9], [13, 9], [15, 9],
]

const COLOURS := {
	# gold, light to dark
	"gold0": "fffbd6", "gold1": "ffe45c", "gold2": "f7b91f", "gold3": "cf7f0e", "gold4": "6b3510",
	# diamond
	"gem0": "ffffff", "gem1": "c4f7ff", "gem2": "74dfff", "gem3": "35a3f0", "gem4": "173f96",
	# heart
	"heart0": "ffe3e6", "heart1": "ff8791", "heart2": "ff2a47", "heart3": "c20c38", "heart4": "5e0626",
	# leaves
	"leaf0": "c4f57c", "leaf1": "70d957", "leaf2": "37a04c", "leaf3": "1c6a48",
	# petals, light and dark
	"white0": "ffffff", "white1": "d5dcff", "yellow0": "fff06b", "yellow1": "ffbf2e",
	"orange0": "ffa64a", "orange1": "ef6a28", "red0": "ff6577", "red1": "d02a50",
	"blue0": "93d5ff", "blue1": "4a90f2", "violet0": "d3a8ff", "violet1": "9560ec",
	"pink0": "ffbfe2", "pink1": "ff6fb9", "teal0": "8af5df", "teal1": "2fc2b2",
	"brown": "7d4320",
	# the princess
	"skin": "ffe0c8", "eye": "432546", "hair": "5b3020",
	# the bear and the ice cream cone
	"fur": "d9a05f",
}

static var _pictures := {} # by group and path: the texture, the game's picture and ours


# The colour to paint with so that the game shows the named colour.
static func ink(name: String) -> Color:
	var slot: Array = SLOTS[COLOURS.keys().find(name)]
	return Color8(slot[0] * 8, 0, slot[1] * 20)


static func fill_slots(palette: Image) -> void:
	for name in COLOURS:
		var slot: Array = SLOTS[COLOURS.keys().find(name)]
		palette.fill_rect(Rect2i(slot[0] * 10, slot[1] * 10, 10, 10), Color(COLOURS[name]))


static func picture(path: String) -> Image:
	if not ResourceLoader.exists(path):
		push_warning("CuteTest: %s is gone, left as it is" % path)
		return null
	var image: Image = load(path).get_image()
	if image.is_compressed():
		image.decompress()
	image.convert(Image.FORMAT_RGBA8)
	return image


# Keeps our version of a picture ready, until show_group.
static func replace(group: String, path: String, image: Image) -> void:
	if not _pictures.has(group):
		_pictures[group] = {}
	_pictures[group][path] = [load(path), picture(path), image]


# Changes the pictures in place, so everything in the game that uses them changes too.
static func show_group(group: String, ours: bool) -> void:
	for entry in _pictures.get(group, {}).values():
		RenderingServer.texture_replace(entry[0].get_rid(), RenderingServer.texture_2d_create(entry[2 if ours else 1]))


# Paints rows of letters; inks gives the colour of each letter. Other letters stay clear.
static func stamp(image: Image, rows: Array, inks: Dictionary, at: Vector2i, scale := 1) -> void:
	var area := Rect2i(Vector2i.ZERO, image.get_size())
	for y in rows.size():
		for x in rows[y].length():
			if not inks.has(rows[y][x]):
				continue
			var spot := Rect2i(at + Vector2i(x, y) * scale, Vector2i.ONE * scale).intersection(area)
			if spot.has_area():
				image.fill_rect(spot, inks[rows[y][x]])


static func size_of(rows: Array) -> Vector2i:
	return Vector2i(rows[0].length(), rows.size())
