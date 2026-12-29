extends RefCounted
# Purple versions of the game's colours, worked out from the originals while the game runs.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")
const PALETTES := "res://systems/style/palettes/"

var _kept := [] # a replaced resource lasts only while something holds it


func recolour_palettes() -> void:
	for file in DirAccess.get_files_at(PALETTES):
		file = file.trim_suffix(".import")
		if not file.begins_with("palette_") or not file.ends_with(".png"):
			continue
		var image: Image = load(PALETTES + file).get_image()
		if image.is_compressed():
			image.decompress()
		image.convert(Image.FORMAT_RGBA8)
		# Each colour is a 10x10 square.
		for y in range(0, image.get_height(), 10):
			for x in range(0, image.get_width(), 10):
				image.fill_rect(Rect2i(x, y, 10, 10), cute(image.get_pixel(x + 5, y + 5)))
		Paint.fill_slots(image)
		var texture := ImageTexture.create_from_image(image)
		texture.take_over_path(PALETTES + file)
		_kept.append(texture)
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
