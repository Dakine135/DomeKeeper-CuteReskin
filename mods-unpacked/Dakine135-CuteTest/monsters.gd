extends RefCounted
# Gives the monsters, their shots and their eggs other pictures: a cute set and a silly set.
# The animations keep their names, frame counts and speed: the game deals damage on certain
# frames and sends frame numbers to other players.

const FOLDER := "res://mods-unpacked/Dakine135-CuteTest/monsters/"
const SCENES := "res://content/monster/"
const WHOLE := { # pictures of parts that are not animations
	"res://content/monster/bloater/bloatersheet_egg2.png": "egg",
	"res://content/monster/bloater/bloatersheet_just_an_eye.png": "", # nothing: the eggs are cute without eyes
	"res://content/monster/tormentor/tormentor_beam.png": "beam",
	"res://content/monster/tormentor/tormentor_beam_start.png": "beam_end",
}
const KEEP := ["flash_rate", "flash_magnitude", "outline"]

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

var look := "" # "cute", "silly" or "" for the game's own

var _table := {} # look -> scene -> node path -> sheet
var _frames := {}
var _textures := {}
var _material := ShaderMaterial.new()


func _init() -> void:
	_material.shader = Shader.new()
	_material.shader.code = SHADER
	var all = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "table.json"))
	for set_name in all:
		_table[set_name] = {}
		for sheet in all[set_name].values():
			_table[set_name].get_or_add(SCENES + sheet.scene + ".tscn", {})[sheet.node] = sheet


func knows(node: Node) -> bool:
	return node.scene_file_path.begins_with(SCENES)


# Before a monster's own _ready, or at any later moment.
func dress(monster: Node) -> void:
	undress(monster)
	if look == "":
		return
	var sheets: Dictionary = _table[look].get(monster.scene_file_path, {})
	var material: ShaderMaterial = null
	for sprite in _sprites(monster):
		var new_picture: Resource = null
		if sprite is AnimatedSprite2D:
			var path := str(monster.get_path_to(sprite))
			if path in ["Sprite2D/SpriteHead", "Sprite2D/SpriteTail"]:
				new_picture = _empty(sprite.sprite_frames) # the new body has its own
			elif sheets.has(path):
				new_picture = _animations(sprite.sprite_frames, sheets[path])
		elif sprite.texture and WHOLE.has(sprite.texture.resource_path):
			var file: String = WHOLE[sprite.texture.resource_path]
			new_picture = _empty_texture() if file == "" or sprite.name.begins_with("BodyCover") else _texture(file)
		if not new_picture:
			continue
		if not material:
			material = _material.duplicate()
		if sprite.material is ShaderMaterial:
			_copy(sprite.material, material)
		sprite.set_meta("cute_plain", [_picture(sprite), sprite.material])
		_change(sprite, new_picture, material)
	_layer(monster, true)


func undress(monster: Node) -> void:
	var materials := {}
	for sprite in _sprites(monster):
		if not sprite.has_meta("cute_plain"):
			continue
		var plain: Array = sprite.get_meta("cute_plain")
		sprite.remove_meta("cute_plain")
		var material: Material = Style.spriteShader
		if plain[1] is ShaderMaterial and plain[1] != Style.spriteShader:
			# One for all parts, with the palette that is in use now.
			material = materials.get_or_add(plain[1], plain[1].duplicate())
			material.set_shader_parameter("palette", Style.palette)
			_copy(sprite.material, material)
			sprite.add_to_group("styleShaderCallback")
		_change(sprite, plain[0], material if monster.is_node_ready() else plain[1])
	_layer(monster, false)


func _sprites(monster: Node) -> Array:
	return monster.find_children("*", "AnimatedSprite2D", true, false) + monster.find_children("*", "Sprite2D", true, false)


# The eggs of the bloater and the breeder grow behind their faces, not over them.
func _layer(monster: Node, behind: bool) -> void:
	if monster.scene_file_path.ends_with("/Breeder.tscn"):
		monster.get_node("Sprite2D").z_index = 1 if behind else 0
	if monster.scene_file_path.ends_with("/Bloater.tscn"):
		for part in monster.get_node("Sprite2D").get_children():
			if part is Node2D:
				part.show_behind_parent = behind


func _copy(from: ShaderMaterial, to: ShaderMaterial) -> void:
	for name in KEEP:
		var value = from.get_shader_parameter(name)
		if value != null:
			to.set_shader_parameter(name, value)


func _picture(sprite: Node2D) -> Resource:
	return sprite.sprite_frames if sprite is AnimatedSprite2D else sprite.texture


func _change(sprite: Node2D, picture: Resource, material: Material) -> void:
	sprite.material = material
	if sprite is Sprite2D:
		sprite.texture = picture
		return
	var animation: StringName = sprite.animation
	var frame: int = sprite.frame
	var progress: float = sprite.frame_progress
	var playing: bool = sprite.is_playing()
	sprite.sprite_frames = picture
	sprite.animation = animation
	if playing:
		sprite.play(animation)
	sprite.set_frame_and_progress(frame, progress)


func _animations(original: SpriteFrames, sheet: Dictionary) -> SpriteFrames:
	if _frames.has(sheet.file):
		return _frames[sheet.file]
	_frames[sheet.file] = null
	# Leave a monster alone if a game update changed its animations.
	for animation in original.get_animation_names():
		if original.get_frame_count(animation) != sheet.anims.get(animation, []).size():
			push_warning("CuteTest: '%s' of %s has changed, not replaced" % [animation, sheet.scene])
			return null
	var picture := _load(sheet.file)
	var parts: Array = sheet.parts.map(func(p):
		var part := AtlasTexture.new()
		part.atlas = picture
		part.region = Rect2(p[6], p[7], p[4], p[5])
		part.margin = Rect2(p[2], p[3], p[0] - p[4], p[1] - p[5])
		return part)
	var frames: SpriteFrames = original.duplicate()
	for animation in sheet.anims:
		for i in sheet.anims[animation].size():
			frames.set_frame(animation, i, parts[sheet.anims[animation][i]], original.get_frame_duration(animation, i))
	_frames[sheet.file] = frames
	return frames


func _empty(original: SpriteFrames) -> SpriteFrames:
	if not _frames.has(original):
		var frames: SpriteFrames = original.duplicate()
		for animation in frames.get_animation_names():
			for i in frames.get_frame_count(animation):
				frames.set_frame(animation, i, _empty_texture(), original.get_frame_duration(animation, i))
		_frames[original] = frames
	return _frames[original]


func _empty_texture() -> Texture2D:
	if not _textures.has("empty"):
		_textures["empty"] = ImageTexture.create_from_image(Image.create(19, 1, false, Image.FORMAT_RGBA8))
	return _textures["empty"]


func _texture(name: String) -> Texture2D:
	var file := "%s_%s.png" % [look, name]
	if not _textures.has(file):
		_textures[file] = _load(file)
	return _textures[file]


func _load(file: String) -> Texture2D:
	var image := Image.new()
	image.load_png_from_buffer(FileAccess.get_file_as_bytes(FOLDER + file))
	return ImageTexture.create_from_image(image)
