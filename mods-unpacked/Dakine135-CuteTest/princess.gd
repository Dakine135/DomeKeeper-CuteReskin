extends CPUParticles2D
# A princess dress for the engineer: one more outfit in the menu, in the four player colours.
# The static part makes the outfit. The node is the glitter behind whoever wears it.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")
const Outfits := preload("res://mods-unpacked/Dakine135-CuteTest/outfits.gd")
const KEEPER := "keeper1"
const SKIN := "skin6"
const FRAME := Vector2i(17, 21)

# t T tiara, h H hair, s skin, e eye, k cheek, m mouth, p q dress, w W trim
const FRONT := [
	"......t.t.t......", "......TtTtT......", ".....hhhhhhh.....", "....hhhhhhhhh....", "....hhssssshh....",
	"....hsesssesh....", "....hsesssesh....", "....hkssmsskh....", "....Hhssssshh....", "....HhwpppwhH....",
	"...ss.ppppp.ss...", "...w..qpppq..w...", ".....pppwppp.....", "....ppqpppqpp....", "...ppqppppqppp...",
	"...wWwwWwwWwwW...", "......w...w......",
]
const BACK := [
	"......t.t.t......", "......TtTtT......", ".....hhhhhhh.....", "....hhhhhhhhh....", "....hhHhhhHhh....",
	"....hhHhhhHhh....", "....hHhhHhhHh....", "....hHhhHhhHh....", "....hhHhhhHhh....", "....HhhHhHhhH....",
	"...ssHhhHhhHss...", "...w.wwhHhww.w...", ".....pwwwwwp.....", "....ppqpwpqpp....", "...ppqppppqppp...",
	"...wWwwWwwWwwW...", "......w...w......",
]
const SIDE := [
	".....t.t.t.......", ".....TtTtT.......", "....hhhhhhh......", "...hhhhhhhhh.....", "...sshhhhhhhh....",
	"...esshhhhhhh....", "...esshhhhhHhh...", "...kssshhhhHhh...", "....sshhhhH.hh...", ".....ppwhhH..h...",
	"....sppphH.......", "...wsqppqh.......", ".....pppppp......", "....ppqppqppp....", "...ppqppppqpppp..",
	"....wWwwWwwWwwW..", ".......w..w......",
]
const REACH := {9: "wsssspppwhhH..h..", 10: ".....sppphH......", 11: ".....qppqh......."}
const WEAR := [ # dress light and dark, hair light and dark
	["pink0", "pink1", "brown", "hair"], ["blue0", "blue1", "gold1", "gold2"],
	["violet0", "violet1", "eye", "hair"], ["yellow0", "yellow1", "orange1", "brown"],
]

static var _kept := [] # made pictures last only while something holds them
static var _frames := []

var _keeper: Node2D


static func add_outfit() -> void:
	var folder := "res://content/keeper/%s/" % KEEPER
	var model: SpriteFrames = load(folder + "spriteframes-skin0-color0.tres")
	for colour in WEAR.size():
		var frames := SpriteFrames.new()
		for animation in model.get_animation_names():
			if not frames.has_animation(animation):
				frames.add_animation(animation)
			frames.set_animation_speed(animation, model.get_animation_speed(animation))
			frames.set_animation_loop(animation, model.get_animation_loop(animation))
			for i in model.get_frame_count(animation):
				# Bob up and down with the engineer's own frames, so tools stay in place.
				var top := model.get_frame_texture(animation, i).get_image().get_used_rect().position.y
				var picture := _draw(animation, i, top - 1, colour)
				frames.add_frame(animation, picture, model.get_frame_duration(animation, i))
		_keep(frames, folder + "spriteframes-%s-color%d.tres" % [SKIN, colour])
		_frames.append(frames)
		_keep(_icon(colour, true), "res://content/icons/loadout_%s-%s-color%d.png" % [KEEPER, SKIN, colour])
	_keep(_icon(0, false), "res://content/icons/loadout_%s-%s.png" % [KEEPER, SKIN])
	# Offered in the menu, but never written to the save game: without the mod there is no such outfit.
	Outfits.add_all()
	GameWorld.unlocks.updated.connect(_offer)
	_offer()


static func _offer() -> void:
	var skins: Dictionary = GameWorld.unlocks.data.get("unlockedSkins", {}).duplicate(true)
	for keeper in [KEEPER] + Outfits.OUTFITS.keys():
		var own: Array = skins.get(keeper, [])
		for skin in [SKIN] if keeper == KEEPER else Outfits.skins(keeper):
			if not own.has(skin):
				own.append(skin)
		skins[keeper] = own
	GameWorld.unlocks.data["unlockedSkins"] = skins


static func _keep(resource: Resource, path: String) -> void:
	resource.take_over_path(path)
	_kept.append(resource)


static func _inks(colour: int, indexed: bool) -> Dictionary:
	var wear: Array = WEAR[colour]
	var names := {
		"t": "gold1", "T": "gold2", "h": wear[2], "H": wear[3], "s": "skin", "e": "eye", "k": "pink1", "m": "red1",
		"p": wear[0], "q": wear[1], "w": "white0", "W": "white1",
	}
	for letter in names:
		names[letter] = Paint.ink(names[letter]) if indexed else Color(Paint.COLOURS[names[letter]])
	return names


static func _draw(animation: String, i: int, top: int, colour: int) -> ImageTexture:
	var side := animation.ends_with("left") or animation.ends_with("right")
	var rows: Array = (SIDE if side else BACK if animation == "up" else FRONT).duplicate()
	if animation.begins_with("drill"):
		for row in REACH:
			rows[row] = REACH[row]
	# The skirt swings.
	var swing: int = [0, 1, 0, -1][i % 4]
	for row in [14, 15]:
		rows[row] = (" " + rows[row]).left(FRAME.x) if swing > 0 else (rows[row] + " ").right(FRAME.x) if swing < 0 else rows[row]
	var image := Image.create(FRAME.x, FRAME.y, false, Image.FORMAT_RGBA8)
	Paint.stamp(image, rows, _inks(colour, true), Vector2i(0, clampi(top, 0, FRAME.y - rows.size())))
	if animation.ends_with("right"):
		image.flip_x()
	return ImageTexture.create_from_image(image)


static func _icon(colour: int, indexed: bool) -> ImageTexture:
	var image := Image.create(11, 17, false, Image.FORMAT_RGBA8)
	Paint.stamp(image, FRONT, _inks(colour, indexed), Vector2i(-3, 0))
	return ImageTexture.create_from_image(image)


func _init() -> void:
	name = "CuteGlitter"
	add_to_group("unstyled")
	emitting = false
	local_coords = false
	show_behind_parent = true
	amount = 26
	lifetime = 0.9
	randomness = 0.5
	position = Vector2(0, 5)
	emission_shape = CPUParticles2D.EMISSION_SHAPE_RECTANGLE
	emission_rect_extents = Vector2(4, 3)
	direction = Vector2.DOWN
	spread = 60.0
	gravity = Vector2(0, 14)
	initial_velocity_min = 3.0
	initial_velocity_max = 14.0
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var star := Image.create(3, 3, false, Image.FORMAT_RGBA8)
	for p in [Vector2i(1, 0), Vector2i(0, 1), Vector2i(1, 1), Vector2i(2, 1), Vector2i(1, 2)]:
		star.set_pixelv(p, Color.WHITE)
	texture = ImageTexture.create_from_image(star)
	var shrink := Curve.new()
	shrink.add_point(Vector2(0, 1))
	shrink.add_point(Vector2(1, 0))
	scale_amount_curve = shrink


func _ready() -> void:
	_keeper = get_parent()


func _process(_delta: float) -> void:
	var worn: bool = _keeper.skinId == SKIN
	emitting = worn and _keeper.keeper_sprite.visible
	if not worn:
		return
	# Some worlds swap the four files around to keep player colours apart. These dresses have the
	# same colours in every world, so always wear the player's own.
	var colour := int(_keeper.colorId.trim_prefix("color")) % _frames.size()
	var sprite: AnimatedSprite2D = _keeper.keeper_sprite
	if sprite.sprite_frames != _frames[colour]:
		var animation := sprite.animation
		var frame := sprite.frame
		sprite.sprite_frames = _frames[colour]
		sprite.play(animation)
		sprite.frame = frame
	color = Color(Paint.COLOURS[["gold1", "white0"][Time.get_ticks_msec() / 120 % 2]])
