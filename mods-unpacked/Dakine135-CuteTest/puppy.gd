extends RefCounted
# Gives a walker the puppy's pictures. The animations keep the walker's names, frame counts and
# speed: the game deals damage on attack frame 5 and sends frame numbers to other players.

const PICTURE := "res://mods-unpacked/Dakine135-CuteTest/puppy.png"
const SIZE := Vector2(76, 40)
const ROWS := {"walk": 8, "attack": 14, "hit": 2, "die": 9}

const SHADER := "shader_type canvas_item;
uniform float flash_rate = 0.0;
uniform float flash_magnitude = 0.0;
uniform bool outline = false;
void fragment() {
	COLOR.rgb += flash_magnitude * 0.5 * (sin(TIME * flash_rate * 6.2831853) + 0.8);
	if (outline && COLOR.a == 0.0) {
		vec2 p = TEXTURE_PIXEL_SIZE;
		float near = texture(TEXTURE, UV + vec2(p.x, 0.0)).a + texture(TEXTURE, UV - vec2(p.x, 0.0)).a
			+ texture(TEXTURE, UV + vec2(0.0, p.y)).a + texture(TEXTURE, UV - vec2(0.0, p.y)).a;
		COLOR = vec4(1.0, 1.0, 1.0, step(0.9, near));
	}
}"

var _frames: SpriteFrames
var _material: ShaderMaterial


func dress(walker: Node) -> void:
	var sprite: AnimatedSprite2D = walker.get_node("Sprite2D")
	if sprite.has_meta("cute_plain"):
		return
	if not _frames:
		_build(sprite.sprite_frames)
	sprite.set_meta("cute_plain", [sprite.sprite_frames, sprite.material])
	_change(sprite, _frames, _material)


func undress(walker: Node) -> void:
	var sprite: AnimatedSprite2D = walker.get_node("Sprite2D")
	if sprite.has_meta("cute_plain"):
		var plain: Array = sprite.get_meta("cute_plain")
		sprite.remove_meta("cute_plain")
		_change(sprite, plain[0], plain[1])


func _change(sprite: AnimatedSprite2D, frames: SpriteFrames, material: Material) -> void:
	var animation := sprite.animation
	var frame := sprite.frame
	var playing := sprite.is_playing()
	sprite.sprite_frames = frames
	sprite.material = material
	sprite.animation = animation
	if playing:
		sprite.play(animation)
	sprite.frame = frame


func _build(original: SpriteFrames) -> void:
	var sheet: Texture2D = _picture()
	_frames = original.duplicate()
	for row in ROWS.size():
		var animation: String = ROWS.keys()[row]
		var count: int = ROWS[animation]
		# Leave an animation alone if a game update changed its length.
		if not original.has_animation(animation) or original.get_frame_count(animation) != count:
			push_warning("CuteTest: walker animation '%s' changed, not replaced" % animation)
			continue
		for i in count:
			var part := AtlasTexture.new()
			part.atlas = sheet
			part.region = Rect2(Vector2(i, row) * SIZE, SIZE)
			_frames.set_frame(animation, i, part, original.get_frame_duration(animation, i))
	var shader := Shader.new()
	shader.code = SHADER
	_material = ShaderMaterial.new()
	_material.shader = shader


func _picture() -> Texture2D:
	var image := Image.new()
	image.load_png_from_buffer(FileAccess.get_file_as_bytes(PICTURE))
	return ImageTexture.create_from_image(image)
