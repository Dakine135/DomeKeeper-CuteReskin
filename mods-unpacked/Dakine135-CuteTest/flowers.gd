extends RefCounted
# Flowers for the mine. Each of the game's plants stays where it was, as a green vine;
# stems, leaves and blossoms grow out of it. Every kind of rock has its own bouquet.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")

const FOLDER := "res://content/map/decorations/"

# p and q are the light and dark petal, c the middle, g and h leaves
const DAISY := ["..p.p..", ".pqpqp.", "pqpppqp", ".ppcpp.", "pqpppqp", ".pqpqp.", "..p.p.."]
const ROUND := [".pp.", "pppq", "pcqq", ".qq."]
const STAR := ["..p..", ".pqp.", "ppcpp", ".qpq.", ".p.p."]
const TULIP := ["p.p.p", "ppppq", "ppqqq", ".pqq.", "..g.."]
const SMALL := [".p.", "pcp", ".q."]
const BELL := ["..g..", ".ppq.", ".ppq.", "pppqq", "p.c.q"]
const SPIKE := [".p.", "pq.", ".pq", "pq.", ".pq", ".g."]
const ROSE := [".ppp.", "pqqpq", "pqpqq", "qppqq", ".qqq."]

const BOUQUETS := {
	"grass": [[DAISY, "white", "yellow1"], [ROUND, "yellow", "orange1"], [STAR, "blue", "yellow0"], [SMALL, "pink", "yellow0"]],
	"mushroom": [[TULIP, "red", "yellow0"], [TULIP, "yellow", "orange1"], [STAR, "teal", "white0"], [SMALL, "white", "yellow1"]],
	"seaweed": [[BELL, "blue", "yellow0"], [SPIKE, "violet", "white0"], [STAR, "pink", "yellow0"], [ROUND, "teal", "white0"]],
	"fuzzy": [[ROSE, "white", "pink1"], [STAR, "blue", "white0"], [ROSE, "red", "red1"], [SMALL, "yellow", "orange1"]],
	"square": [[DAISY, "yellow", "brown"], [ROUND, "orange", "yellow0"], [TULIP, "violet", "white0"], [SMALL, "white", "yellow1"]],
}

# Pictures side by side in each file.
const SHEETS := {
	"grass": {"Ceiling1": 5, "CornerCeiling1": 5, "CornerFloor1": 4, "EdgeCeiling1": 5, "EdgeFloor1": 5, "Floor1": 5, "Floor2": 5},
	"mushroom": {"Ceiling1": 10, "CornerCeiling1": 5, "Floor1": 5, "Floor2": 5, "Wall1": 5, "Wall2": 5},
	"seaweed": {"Ceiling1": 10, "CornerCeiling1": 8, "Floor1": 7, "Floor2": 8, "Wall1": 7},
	"fuzzy": {"Ceiling1": 5, "CornerCeiling1": 7, "CornerFloor1": 5, "EdgeCeiling1": 6, "EdgeFloor1": 4, "Floor1": 5, "Floor2": 7, "Wall1": 5, "Wall2": 7},
	"square": {"ceiling small": 5, "ceiling group large": 4, "edges ceiling": 5, "edges ground": 5, "ground group": 10},
}


# The game shows plants in the colours they are painted in, without the palette.
static func _colour(name: String) -> Color:
	return Color(Paint.COLOURS[name])


static func prepare() -> void:
	for kind in SHEETS:
		for file in SHEETS[kind]:
			var path := FOLDER + "%s/%s.png" % [kind, file]
			var old := Paint.picture(path)
			if old and old.get_width() % int(SHEETS[kind][file]) == 0:
				Paint.replace("flowers", path, _grow(old, SHEETS[kind][file], kind, file))


static func _grow(old: Image, count: int, kind: String, file: String) -> Image:
	var image := Image.create(old.get_width(), old.get_height(), false, Image.FORMAT_RGBA8)
	var width := old.get_width() / count
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(kind + file) # the same flowers every time
	for i in count:
		var frame := Rect2i(i * width, 0, width, old.get_height())
		var vine := []
		for x in range(frame.position.x, frame.end.x):
			for y in range(frame.end.y):
				if old.get_pixel(x, y).a > 0.0:
					vine.append(Vector2i(x, y))
		for p in vine:
			image.set_pixelv(p, _colour(["leaf1", "leaf2", "leaf2", "leaf3"][rng.randi() % 4]))
		if vine.is_empty():
			continue
		var way := 0
		if file.begins_with("Floor") or file.begins_with("ground"):
			way = -1
		elif file.begins_with("Ceiling") or file.begins_with("ceiling"):
			way = 1
		_bloom(image, frame, vine, way, BOUQUETS[kind], rng)
	return image


# way: -1 grows up from the floor, 1 hangs from the ceiling, 0 sits on a wall or corner
static func _bloom(image: Image, frame: Rect2i, vine: Array, way: int, bouquet: Array, rng: RandomNumberGenerator) -> void:
	var places := vine.duplicate()
	for i in range(places.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var swap = places[i]
		places[i] = places[j]
		places[j] = swap
	var taken := []
	for place: Vector2i in places:
		if taken.size() >= 7:
			break
		if taken.any(func(t): return absi(t.x - place.x) < 5 and (way != 0 or absi(t.y - place.y) < 5)):
			continue
		taken.append(place)
		# The first is always a big one, so no plant is without a proper flower.
		var flower: Array = bouquet[rng.randi() % (2 if taken.size() == 1 else bouquet.size())]
		var rows: Array = flower[0]
		var size: Vector2i = Paint.size_of(rows)
		var centre := place
		if way != 0:
			var room := (place.y - frame.position.y if way < 0 else frame.end.y - 1 - place.y) - size.y / 2
			var stem := clampi(rng.randi_range(2, 7), 0, maxi(room, 0))
			for s in stem:
				var p := place + Vector2i(0, way * (s + 1))
				image.set_pixelv(p, _colour("leaf2"))
				if s == 1:
					for side in [-1, 1]:
						var leaf := p + Vector2i(side, 0)
						if frame.has_point(leaf):
							image.set_pixelv(leaf, _colour("leaf0" if side < 0 else "leaf1"))
			centre.y += way * stem
		var at := (centre - size / 2).clamp(frame.position, frame.end - size)
		Paint.stamp(image, rows, {
			"p": _colour(flower[1] + "0"), "q": _colour(flower[1] + "1"), "c": _colour(flower[2]), "g": _colour("leaf1"),
		}, at)
