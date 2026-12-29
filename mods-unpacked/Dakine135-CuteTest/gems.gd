extends RefCounted
# Iron becomes gold, water becomes diamonds, cobalt (the game calls it sand) becomes hearts.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")

const SHEET := "res://content/map/border/resources_sheet.png"
const TILE := 24

# a is the lightest, e the outline
const GOLD8 := [".eeeeee.", "eaaaabbe", "eabbbbce", "eabaabce", "eabaabce", "eabbbbce", "ebcccdde", ".eeeeee."]
const GOLD7 := [".eeeee.", "eaaabbe", "eabbbce", "eabacce", "eabbbce", "ebcccde", ".eeeee."]
const GEM9 := ["..eeeee..", ".eaabbce.", "eaabbbcde", "ebbabccde", ".ebbccde.", "..ebcde..", "...ede...", "....e...."]
const GEM8 := ["..eeee..", ".eaabce.", "eaabbcde", ".ebbcde.", "..ebde..", "...ee...", "........"]
const GEM7 := [".eeeee.", "eaabbce", "ebabcde", ".ebcde.", "..ede..", "...e...", "......."]
const GEM5 := [".eee.", "eabce", "ebcde", ".ede.", "..e.."]
const HEART9 := [".eee.eee.", "eabbebbce", "eabbbbbce", "ebbbbbcce", ".ebbbcce.", "..ebcce..", "...ece...", "....e...."]
const HEART8 := [".ee..ee.", "eabeebce", "eabbbbce", "ebbbbcce", ".ebbcce.", "..ebce..", "...ee...", "........"]
const HEART7 := [".ee.ee.", "eabebce", "ebbbbce", ".ebbce.", "..ece..", "...e..."]
const HEART5 := [".b.b.", "babbc", "bbbcc", ".bcc.", "..c.."]
const SPARKLE := ["..a..", "..a..", "aa.aa", "..a..", "..a.."]


static func inks(name: String) -> Dictionary:
	var all := {}
	for i in 5:
		all["abcde"[i]] = Paint.ink(name + str(i))
	return all


static func prepare(palette: Image) -> void:
	_items()
	_rock(palette)


static func _items() -> void:
	var drops := "res://content/drop/"
	var icons := "res://content/icons/"
	_single(drops + "iron/iron_smol.png", GOLD8, "gold")
	_single(drops + "water/water_smol.png", GEM8, "gem", Vector2i(0, 1))
	_single(drops + "sand/sand_smol.png", HEART9, "heart", Vector2i(0, 1))
	_single(icons + "icon_iron.png", GOLD8, "gold", Vector2i.ZERO, 3)
	_single(icons + "icon_water.png", GEM8, "gem", Vector2i(0, 1), 3)
	_single(icons + "icon_sand.png", HEART8, "heart", Vector2i(0, 1), 3)
	_single("res://content/gadgets/furnace/iron2_cellar.png", GOLD7, "gold")
	_single("res://content/gadgets/furnace/water_cellar.png", GEM7, "gem")
	_shine(drops + "resourceshine-Sheet.png")
	for pair in [["iron", "gold"], ["water", "gem"], ["sand", "heart"]]:
		_crumbs("res://content/map/tile/tile-break-dirt-particle_%s.png" % pair[0], pair[1])
	for pair in [["iron", "gold"], ["water", "gem"], ["cobalt", "heart"]]:
		_crumbs("res://content/gamemode/prestige/mini_%s.png" % pair[0], pair[1])


static func _single(path: String, rows: Array, name: String, at := Vector2i.ZERO, scale := 1) -> void:
	var old := Paint.picture(path)
	if not old:
		return
	var image := Image.create(old.get_width(), old.get_height(), false, Image.FORMAT_RGBA8)
	Paint.stamp(image, rows, inks(name), at * scale, scale)
	Paint.replace("gems", path, image)


# A glint that runs over an item: 4 pictures each for cobalt, water and iron.
static func _shine(path: String) -> void:
	var old := Paint.picture(path)
	if not old or old.get_size() != Vector2i(36, 27):
		return
	var image := Image.create(36, 27, false, Image.FORMAT_RGBA8)
	var kinds := [[HEART9, "heart", 1], [GEM8, "gem", 1], [GOLD8, "gold", 0]]
	for row in 3:
		for step in 4:
			var at := Vector2i(step * 9, row * 9)
			Paint.stamp(image, kinds[row][0], inks(kinds[row][1]), at + Vector2i(0, kinds[row][2]))
			for y in 9:
				for x in 9:
					var glint: bool = [false, x + y < 7, true, x + y > 9][step]
					if glint and image.get_pixel(at.x + x, at.y + y).a > 0.0:
						image.set_pixel(at.x + x, at.y + y, Paint.ink(kinds[row][1] + "0"))
	Paint.replace("gems", path, image)


static func _crumbs(path: String, name: String) -> void:
	var image := Paint.picture(path)
	if not image:
		return
	for y in image.get_height():
		for x in image.get_width():
			if image.get_pixel(x, y).a > 0.0:
				image.set_pixel(x, y, Paint.ink(name + str(1 + (x * 3 + y * 5) % 3)))
	Paint.replace("gems", path, image)


# The resources stuck in the rock. The sheet has 24x24 tiles: cobalt in rows 0-3, water in 4-7,
# iron in 8-11. Columns 0-3 are pieces around the edge, the rest is the full tile.
static func _rock(palette: Image) -> void:
	var sheet := Paint.picture(SHEET)
	if not sheet or sheet.get_size() != Vector2i(288, 288):
		return
	for row in 12:
		for column in 7:
			if row < 3 and column > 3 or row == 3 and column > 2 or row > 3 and row < 11 and column > 4:
				continue
			var tile := Rect2i(column * TILE, row * TILE, TILE, TILE)
			if row < 4:
				_restamp(sheet, tile, [[8, HEART9], [6, HEART7], [0, HEART5]], "heart")
			elif row < 8:
				_restamp(sheet, tile, [[8, GEM9], [6, GEM7], [0, GEM5]], "gem")
			else:
				_gild(sheet, tile, palette)
	Paint.replace("gems", SHEET, sheet)


# Puts a new picture where each lump was, by the lump's size.
static func _restamp(sheet: Image, tile: Rect2i, stamps: Array, name: String) -> void:
	var lumps := _lumps(sheet, tile)
	sheet.fill_rect(tile, Color.TRANSPARENT)
	lumps.sort_custom(func(a, b): return a.get_area() < b.get_area())
	for lump: Rect2i in lumps:
		for option in stamps:
			if maxi(lump.size.x, lump.size.y) >= option[0]:
				var size: Vector2i = Paint.size_of(option[1])
				var at := lump.position + (lump.size - size) / 2
				at = at.clamp(tile.position, tile.end - size)
				Paint.stamp(sheet, option[1], inks(name), at)
				break


static func _lumps(sheet: Image, tile: Rect2i) -> Array:
	var seen := {}
	var lumps := []
	for y in range(tile.position.y, tile.end.y):
		for x in range(tile.position.x, tile.end.x):
			var todo := [Vector2i(x, y)]
			var box := Rect2i(x, y, 1, 1)
			var count := 0
			while todo:
				var p: Vector2i = todo.pop_back()
				if seen.has(p) or not tile.has_point(p) or sheet.get_pixelv(p).a == 0.0:
					continue
				seen[p] = true
				count += 1
				box = box.expand(p).merge(Rect2i(p, Vector2i.ONE))
				for dy in [-1, 0, 1]:
					for dx in [-1, 0, 1]:
						todo.append(p + Vector2i(dx, dy))
			if count > 1:
				lumps.append(box)
	return lumps


# Keeps the nuggets' shapes: the lighter a spot was, the lighter the gold. The largest one sparkles.
static func _gild(sheet: Image, tile: Rect2i, palette: Image) -> void:
	var largest := Rect2i()
	for lump: Rect2i in _lumps(sheet, tile):
		if lump.get_area() > largest.get_area():
			largest = lump
	for y in range(tile.position.y, tile.end.y):
		for x in range(tile.position.x, tile.end.x):
			var c := sheet.get_pixel(x, y)
			if c.a == 0.0:
				continue
			var slot := Vector2i(mini(31, int((0.5 / 32 + c.r) * 32)), mini(12, int((0.5 / 12 + c.b) * 13)))
			var light := palette.get_pixelv(slot * 10 + Vector2i(5, 5)).get_luminance()
			sheet.set_pixel(x, y, Paint.ink("gold1" if light > 0.75 else "gold2" if light > 0.5 else "gold3"))
	if maxi(largest.size.x, largest.size.y) > 5:
		var at := (largest.position - Vector2i(1, 1)).clamp(tile.position, tile.end - Vector2i(5, 5))
		Paint.stamp(sheet, SPARKLE, inks("gold"), at)
