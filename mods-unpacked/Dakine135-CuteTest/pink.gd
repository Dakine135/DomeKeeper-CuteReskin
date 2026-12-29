extends RefCounted
# Purple versions of the game's colours, worked out from the originals while the game runs.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")
const PALETTES := "res://systems/style/palettes/"

var _palettes := {} # by path: the game's colours and the purple ones, both with our extra colours


func prepare() -> void:
	for file in DirAccess.get_files_at(PALETTES):
		file = file.trim_suffix(".import")
		if not file.begins_with("palette_") or not file.ends_with(".png"):
			continue
		var plain: Image = Paint.picture(PALETTES + file)
		var image: Image = plain.duplicate()
		# Each colour is a 10x10 square.
		for y in range(0, image.get_height(), 10):
			for x in range(0, image.get_width(), 10):
				image.fill_rect(Rect2i(x, y, 10, 10), cute(image.get_pixel(x + 5, y + 5)))
		Paint.fill_slots(image)
		Paint.fill_slots(plain)
		_palettes[PALETTES + file] = [plain, image, null]


func switch(on: bool) -> void:
	for path in _palettes:
		var texture := ImageTexture.create_from_image(_palettes[path][1 if on else 0])
		texture.take_over_path(path)
		_palettes[path][2] = texture # lasts only while something holds it
	Style.setPalette(Style.paletteId)


# Dark and grey colours turn purple; bright ones keep their hue, only softer.
static func cute(c: Color) -> Color:
	if c == Color.WHITE or c == Color.BLACK or c.a == 0.0:
		return c
	var strong := smoothstep(0.35, 0.6, c.s) * smoothstep(0.45, 0.75, c.v)
	# Water and cobalt are pale blue and purple: keep them apart from the rock.
	if c.h > 0.45 and c.h < 0.8:
		strong = maxf(strong, smoothstep(0.15, 0.35, c.s) * smoothstep(0.45, 0.65, c.v))
	# Dark purple shadows, lilac highlights.
	var light := pow(c.v, 0.6)
	var purple := Color.from_hsv(lerpf(0.72, 0.8, light), lerpf(0.62, 0.2, light), minf(1.0, 0.1 + 0.95 * light), c.a)
	var soft := Color.from_hsv(c.h, c.s * 0.7, minf(1.0, c.v * 1.12), c.a)
	return purple.lerp(soft, strong)
