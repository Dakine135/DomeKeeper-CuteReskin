extends CPUParticles2D
# Four more outfits each for the Assessor, the Infiltrator and the Beastmaster, in the four player
# colours. The static part draws them from the shared parts below when the game starts, and moves
# them like the character's own frames. The node is the glitter behind whoever wears one.

const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")

# h H hair or hood, s skin, e eye, k cheek, m mouth, p q outfit in the player's colour, w W white,
# t T gold, g G leaves, r red, f F waffle or fur. Small x y are the wings.
const HEAD := {
	"front": ["....hhhhh....", "...hhhhhhh...", "..hhssssshh..", "..hsesssesh..", "..hsesssesh..", "..hkssmsskh..", "..Hhssssshh.."],
	"back": ["....hhhhh....", "...hhhhhhh...", "..hHhhHhhHh..", "..hHhhHhhHh..", "..hHhhHhhHh..", "..hHhhHhhHh..", "..HHhhHhhHH.."],
	"side": ["....hhhhhh...", "...hhhhhhhh..", "...sshhhhhh..", "...esshhhhh..", "...esshhhhh..", "...kssshhhH..", "....sshhhH..."],
}

# Worn on the head: [first row, counted from the top of the hair, picture]. A "side" is for seen from the side.
const HATS := {
	"crown": {"front": [-2, ["....t.t.t....", "....TtTtT...."]], "side": [-2, [".....t.t.t...", ".....TtTtT..."]]},
	"feelers": {"front": [-2, ["...t.....t...", "....T...T...."]], "side": [-2, ["...t...t.....", "....T...T...."]]},
	"flowers": {"front": [-1, ["....p.w.p....", "..gpwpgpwpg..", "...g..g..g..."]], "side": [-1, ["....p.w.p....", "...gpwpgpwg..", "....g..g....."]]},
	"bow": {"front": [-2, ["..pp.....pp..", "..pqp...pqp..", "..pqqpwpqqp..", "..pp.....pp.."]], "side": [-2, [".....pp..pp..", ".....pqwwqp..", ".....pp..pp.."]]},
	"bunny": {"front": [-4, ["...pp...pp...", "...pk...kp...", "...pk...kp...", "...pk...kp..."]], "side": [-4, [".....pp.pp...", ".....kp.kp...", ".....kp.kp...", ".....kp.kp..."]]},
	"kitty": {"front": [-2, ["..p.......p..", "..pp.....pp..", "..pkp...pkp.."]], "side": [-2, ["....p...p....", "....pp..pp...", "....kp..kp..."]]},
	"bear": {"front": [-1, ["..ppp...ppp..", "..pkp...pkp.."]], "side": [-1, ["....ppp.pp...", "....pkp.pp..."]]},
	"cupcake": {"front": [-4, ["......r......", ".....rrr.....", "....pwppp....", "...ppppwpp...", "..pwppppppw..", "..qpqqpqqpq.."]]},
	"berry": {"front": [-2, ["......g......", "...ggGgGgg...", "...pgppgpg...", "..pwpppwppp.."]]},
	"scoop": {"front": [-4, [".....rr......", ".....rrp.....", "....ppwppq...", "...pppppppq..", "..pwpppppwpq.", "..qpqpqqpqp.."]]},
}

# Hair at both sides of the head, behind it.
const HAIR := {
	"twin": [2, ["hh.........hh", "hh.........hh", "hh.........hh", "hH.........Hh", "Hh.........hH", ".h.........h."]],
	"long": [6, ["..hh.....hh..", "..hh.....hh..", "..hH.....Hh..", "..Hh.....hH..", "...h.....h..."]],
}

const BODIES := {
	"gown": [".....wpppw.....", "..ssspppppsss..", "..w..qpppq..w..", "....pppwppp....", "...ppqpppqpp...", "...pqppppqpp...", "..ppqpppppqpp..", "..wWwwWwwWwwW..", ".....w...w....."],
	"petals": [".....gpppg.....", "..ssspppppsss..", "..s..qpppq..s..", "....ppppppp....", "...pqpqpqpqp...", "...q.p.q.p.q...", ".....s...s.....", ".....g...g....."],
	"onesie": ["....ppppppp....", "..pppwwwwwppp..", "..pp.wwwww.pp..", "..WW.wwwww.WW..", "....pwwwwwp....", "....ppppppp....", "....ppp.ppp....", "....WWW.WWW...."],
	"cup": [".....wpppw.....", "..sspppppppss..", "..spwppppwpps..", "...qpqqpqqpq...", "...wqwqwqwqw...", "....qwqwqwq....", "....wqwqwqw....", "....qwqwqwq....", ".....s...s....."],
	"cone": [".....wpppw.....", "..sspwpppppss..", "..s.ppppwpp.s..", "...qpqqpqpqq...", "....fFfFfFf....", "....FfFfFfF....", ".....fFfFf.....", ".....FfFfF.....", "......fFf......", ".......f......."],
}
const PAWS := ["....ppppppp....", "...ppppppppp...", ".WWpppwppppp...", ".....wwppppp...", ".....wwppppp...", ".....ppppppp...", "....ppp.ppp....", "....WWW.WWW...."]
const WINGS := ["xx...........xx", "xyx.........xyx", "xyyx.......xyyx", ".xyyx.....xyyx.", "..xxxx...xxxx..", "..xyx.....xyx..", "..xx.......xx.."]
const WAND := [".t.", "twt", ".t.", ".T.", ".T."]
# The Infiltrator is small: only this much fits between head and feet.
const SKIRT := ["....ppwpp....", "...ppqpqpp...", "..wWwWwWwWw.."]

# Hair: two colours, or "suit" for a hood in the colour of the outfit. rope: the Infiltrator's cable.
const OUTFITS := {
	"keeper2": [
		{"hat": "feelers", "hair": ["gold1", "gold2"], "body": "petals", "wings": true, "glitter": true},
		{"hat": "bunny", "hair": ["suit"], "body": "onesie", "tail": "w"},
		{"hat": "crown", "hair": ["violet1", "eye"], "body": "gown", "sides": "long", "glitter": true},
		{"hat": "cupcake", "hair": ["brown", "hair"], "body": "cup"},
	],
	"keeper3": [
		{"hat": "bow", "hair": ["gold1", "gold2"], "sides": "twin", "skirt": true, "rope": "pq", "glitter": true},
		{"hat": "kitty", "hair": ["suit"], "rope": "pp"},
		{"hat": "crown", "hair": ["brown", "hair"], "sides": "long", "skirt": true, "rope": "tT", "glitter": true},
		{"hat": "berry", "hair": ["orange1", "red1"], "seeds": true, "rope": "gG"},
	],
	"keeper4": [
		{"hat": "flowers", "hair": ["brown", "hair"], "body": "gown", "sides": "long", "leafy": true, "glitter": true},
		{"hat": "bear", "hair": ["suit"], "body": "onesie", "tail": "p"},
		{"hat": "crown", "hair": ["orange0", "orange1"], "body": "gown", "glitter": true},
		{"hat": "scoop", "hair": ["fur", "brown"], "body": "cone"},
	],
}
const EDGE := 4
const FIRST := 6 # skin6 to skin9; the game itself has up to skin5
const WEAR := [["pink0", "pink1"], ["blue0", "blue1"], ["violet0", "violet1"], ["yellow0", "yellow1"]]
const LETTERS := {
	"s": "skin", "e": "eye", "k": "pink1", "m": "red1", "w": "white0", "W": "white1", "t": "gold1", "T": "gold2",
	"g": "leaf1", "G": "leaf2", "r": "red0", "f": "fur", "F": "brown", "x": "teal0", "y": "white0",
}

static var _kept := []
static var _frames := {} # by "keeper-skin", one for each colour

var _keeper: Node2D


static func add_all() -> void:
	for keeper in OUTFITS:
		var folder := "res://content/keeper/%s/" % keeper
		var path := folder + "spriteframes-skin0-color0.tres"
		if not ResourceLoader.exists(path):
			push_warning("CuteTest: %s is gone, no outfits for it" % keeper)
			continue
		var model: SpriteFrames = load(path)
		var poses := _poses(keeper, model)
		for i in OUTFITS[keeper].size():
			_make(keeper, folder, i, model, poses)


static func skins(keeper: String) -> Array:
	return range(OUTFITS[keeper].size()).map(func(i): return "skin%d" % (FIRST + i)) if OUTFITS.has(keeper) else []


static func _make(keeper: String, folder: String, i: int, model: SpriteFrames, poses: Array) -> void:
	var outfit: Dictionary = OUTFITS[keeper][i]
	var skin := "skin%d" % (FIRST + i)
	# Some room for hats. The frames are centred, so the same on every side.
	var cell := Vector2i(model.get_frame_texture(poses[0].animation, 0).get_size()) + Vector2i.ONE * EDGE * 2
	var sheets := []
	for colour in WEAR.size():
		sheets.append(Image.create(cell.x * 16, cell.y * ceili(poses.size() / 16.0), false, Image.FORMAT_RGBA8))
	var inks := WEAR.map(func(wear): return _inks(outfit, wear, true))
	var first := {}
	for n in poses.size():
		var dots := _small(outfit, poses[n]) if keeper == "keeper3" else _tall(outfit, poses[n])
		if poses[n].animation in ["default", "idle"] and poses[n].index == 0:
			first = dots
		var corner := Vector2i(n % 16, n / 16) * cell
		for at: Vector2i in dots:
			var dot := at + Vector2i.ONE * EDGE
			if dot.x < 0 or dot.y < 0 or dot.x >= cell.x or dot.y >= cell.y:
				continue
			for colour in sheets.size():
				sheets[colour].set_pixelv(corner + dot, inks[colour][dots[at]])
	var all := []
	for colour in WEAR.size():
		var sheet := ImageTexture.create_from_image(sheets[colour])
		var frames := SpriteFrames.new()
		for animation in model.get_animation_names():
			if not frames.has_animation(animation):
				frames.add_animation(animation)
			frames.set_animation_speed(animation, model.get_animation_speed(animation))
			frames.set_animation_loop(animation, model.get_animation_loop(animation))
		for n in poses.size():
			var part := AtlasTexture.new()
			part.atlas = sheet
			part.region = Rect2(Vector2i(n % 16, n / 16) * cell, cell)
			frames.add_frame(poses[n].animation, part, model.get_frame_duration(poses[n].animation, poses[n].index))
		_keep(frames, folder + "spriteframes-%s-color%d.tres" % [skin, colour])
		all.append(frames)
		_keep(_icon(first, _inks(outfit, WEAR[colour], true)), "res://content/icons/loadout_%s-%s-color%d.png" % [keeper, skin, colour])
	_keep(_icon(first, _inks(outfit, WEAR[0], false)), "res://content/icons/loadout_%s-%s.png" % [keeper, skin])
	_frames[keeper + "-" + skin] = all


static func _keep(resource: Resource, path: String) -> void:
	resource.take_over_path(path)
	_kept.append(resource)


static func _inks(outfit: Dictionary, wear: Array, indexed: bool) -> Dictionary:
	var names := LETTERS.duplicate()
	names["p"] = wear[0]
	names["q"] = wear[1]
	var hood: bool = outfit.hair[0] == "suit"
	names["h"] = wear[0] if hood else outfit.hair[0]
	names["H"] = wear[1] if hood else outfit.hair[1]
	for letter in names:
		names[letter] = Paint.ink(names[letter]) if indexed else Color(Paint.COLOURS[names[letter]])
	return names


# The picture for the menu, without the cable of the Infiltrator.
static func _icon(dots: Dictionary, inks: Dictionary) -> ImageTexture:
	var box := Rect2i()
	for dot: Vector2i in dots:
		if dots[dot] in ["s", "e", "h"]:
			box = box.expand(dot) if box else Rect2i(dot, Vector2i.ONE)
	box = Rect2i(box.position.x + box.size.x / 2 - 7, box.position.y - 5, 15, 21)
	var image := Image.create(box.size.x, box.size.y, false, Image.FORMAT_RGBA8)
	for dot: Vector2i in dots:
		if box.has_point(dot):
			image.set_pixelv(dot - box.position, inks[dots[dot]])
	var used := image.get_used_rect()
	return ImageTexture.create_from_image(image.get_region(used))


# What every frame of the character's own look tells: where the body is and which way it leans.
static func _poses(keeper: String, model: SpriteFrames) -> Array:
	var poses := []
	var sheets := {}
	for animation in model.get_animation_names():
		for index in model.get_frame_count(animation):
			var texture := model.get_frame_texture(animation, index)
			var image: Image
			if texture is AtlasTexture and texture.margin == Rect2():
				if not sheets.has(texture.atlas):
					sheets[texture.atlas] = _plain(texture.atlas.get_image())
				image = sheets[texture.atlas].get_region(Rect2i(texture.region))
			else:
				image = _plain(texture.get_image())
			var pose := {"animation": str(animation), "index": index, "view": "front", "flip": false}
			if animation.contains("left") or animation.contains("right"):
				pose.view = "side"
				pose.flip = animation.contains("right")
			elif animation in ["up", "push_up", "punch_up", "climb_up", "climb_down"]:
				pose.view = "back"
			if keeper == "keeper3":
				_read_small(image, pose)
			else:
				_read_tall(image, pose)
			poses.append(pose)
	return poses


static func _plain(image: Image) -> Image:
	if image.is_compressed():
		image.decompress()
	image.convert(Image.FORMAT_RGBA8)
	return image


# The Assessor and the Beastmaster float upright: their outfits are drawn whole.
static func _read_tall(image: Image, pose: Dictionary) -> void:
	var sum := Vector2.ZERO
	var count := 0
	var used := image.get_used_rect()
	var rows := {}
	for y in range(used.position.y, used.end.y):
		var xs := []
		for x in range(used.position.x, used.end.x):
			var c := image.get_pixel(x, y)
			if c.a > 0.0 and c.g < 0.3: # the dark cloth, not the sparks around it
				xs.append(x)
				sum += Vector2(x, y)
				count += 1
		if xs.size() > 2:
			rows[y] = xs[xs.size() / 2]
	pose.middle = Vector2i((sum / maxi(count, 1)).round()) if count else image.get_size() / 2
	pose.lean = 0.0
	if rows.size() > 8:
		var keys := rows.keys()
		pose.lean = clampf(float(rows[keys[1]] - rows[keys[-3]]) / keys.size(), -0.3, 0.3)


static func _tall(outfit: Dictionary, pose: Dictionary) -> Dictionary:
	var dots := {}
	var view: String = pose.view
	var body: Array = BODIES[outfit.body].duplicate()
	var beat: int = [0, 1, 0, -1][pose.index % 4]
	var reaching: bool = pose.animation.begins_with("punch") or pose.animation.begins_with("push")
	if view == "side":
		if outfit.body == "onesie":
			body = PAWS.duplicate()
		else:
			# One arm, held out in front.
			for row in [1, 2]:
				body[row] = "...." + body[row].substr(4, 7) + "...."
			body[1] = ("sss" if reaching else ".ss").rpad(4, "s") + body[1].substr(4)
	elif reaching:
		# The arms go up and down in turn.
		var arms: String = body[2]
		body[2] = arms.left(4) + body[2].substr(4, 7) + body[1].right(4) if beat >= 0 else body[1].left(4) + body[2].substr(4)
	# The hem swings.
	for row in range(body.size() - 3, body.size()):
		if beat > 0:
			body[row] = (" " + body[row]).left(15)
		elif beat < 0:
			body[row] = (body[row] + " ").right(15)
	var at := Vector2i(-7, 0) # from the neck
	if outfit.get("wings"):
		var flap := 1 if pose.index % 4 < 2 else 0
		for row in WINGS.size():
			var left: String = WINGS[row].left(7)
			var right: String = WINGS[row].right(7)
			if view != "side":
				_stamp(dots, [left], at + Vector2i(flap, row - 2))
			_stamp(dots, [right], at + Vector2i(8 - flap - (1 if view == "side" else 0), row - 2))
	if outfit.has("sides") and view != "side":
		_stamp(dots, HAIR[outfit.sides][1], Vector2i(-6, HAIR[outfit.sides][0] - 7))
	if outfit.has("tail") and view == "back":
		body = body.map(func(row): return row.replace("w", "p"))
	_stamp(dots, body, at)
	if outfit.has("sides") and view != "front":
		# Down the back.
		var back := ["hhhhh", "hHhHh", "hhHhh", "HhhhH", ".HhH."] if view == "back" else ["hhh", "hHh", "hhH", "Hh.", ".H."]
		_stamp(dots, back, Vector2i(-2 if view == "back" else 2, 0))
	if outfit.has("tail") and view != "front":
		_stamp(dots, [".t.".replace("t", outfit.tail), "ttt".replace("t", outfit.tail), ".t.".replace("t", outfit.tail)], Vector2i(-1 if view == "back" else 5, 4))
	if outfit.get("leafy"):
		_stamp(dots, ["g.g.g.g.g"], Vector2i(-4, 6))
		_stamp(dots, ["ggggg"], Vector2i(-2, 2))
	_head(dots, outfit, view, Vector2i(-6, -7))
	if outfit.get("wings") and view != "back":
		_stamp(dots, WAND, Vector2i(-9 if view == "side" else 6, -2))
	var placed := {}
	for dot: Vector2i in dots:
		var x: int = -dot.x if pose.flip else dot.x
		placed[Vector2i(pose.middle.x + x - roundi(dot.y * pose.lean), pose.middle.y + dot.y)] = dots[dot]
	return placed


static func _head(dots: Dictionary, outfit: Dictionary, view: String, at: Vector2i) -> void:
	var rows: Array = HEAD[view]
	if view == "back" and outfit.hair[0] == "suit":
		rows = rows.map(func(row): return row.replace("H", "h"))
	_stamp(dots, rows, at)
	var hat: Dictionary = HATS[outfit.hat]
	var worn: Array = hat.get(view, hat.front)
	rows = worn[1]
	if view == "back":
		rows = rows.map(func(row): return row.replace("k", "p"))
	_stamp(dots, rows, at + Vector2i(0, worn[0]))


static func _stamp(dots: Dictionary, rows: Array, at: Vector2i) -> void:
	for y in rows.size():
		var row: String = rows[y]
		for x in row.length():
			if row[x] != "." and row[x] != " ":
				dots[at + Vector2i(x, y)] = row[x]


# The Infiltrator runs, climbs and rolls: here the arms, legs and cable of each frame stay, in new
# colours, and get the new head.
static func _read_small(image: Image, pose: Dictionary) -> void:
	var solid := {}
	var eye := Vector2i(-1, -1)
	var used := image.get_used_rect()
	for y in range(used.position.y, used.end.y):
		for x in range(used.position.x, used.end.x):
			var c := image.get_pixel(x, y)
			if c.a > 0.0:
				solid[Vector2i(x, y)] = c.g
				if c.g > 0.85 and eye.x < 0:
					eye = Vector2i(x, y)
	# The body is what a 3x3 brush can fill.
	var body := {}
	for p: Vector2i in solid:
		var full := true
		for dy in 3:
			for dx in 3:
				if not solid.has(p + Vector2i(dx, dy)):
					full = false
		if full:
			for dy in 3:
				for dx in 3:
					body[p + Vector2i(dx, dy)] = true
	# What is left: short pieces are arms and legs, long ones the cable.
	var limbs := {}
	var rope := {}
	var seen := {}
	for p: Vector2i in solid:
		if body.has(p) or seen.has(p):
			continue
		var piece := []
		var todo := [p]
		while todo:
			var q: Vector2i = todo.pop_back()
			if seen.has(q) or not solid.has(q) or body.has(q):
				continue
			seen[q] = true
			piece.append(q)
			for dy in [-1, 0, 1]:
				for dx in [-1, 0, 1]:
					todo.append(q + Vector2i(dx, dy))
		var into := rope if piece.size() > 7 else limbs
		for q in piece:
			into[q] = solid[q]
	pose.body = body
	pose.limbs = limbs
	pose.rope = rope
	pose.rolling = pose.animation.begins_with("roll_")
	var top := 99
	var middle := Vector2.ZERO
	for p: Vector2i in body:
		top = mini(top, p.y)
		middle += Vector2(p)
	pose.middle = Vector2i((middle / maxi(body.size(), 1)).round())
	if eye.x >= 0:
		# The visor's front end tells where the face is.
		var ahead := Vector2i(1 if pose.flip else -1, 0)
		while solid.get(eye + ahead, 0.0) > 0.5:
			eye += ahead
		pose.head = eye + Vector2i((-2 if pose.flip else 2) if pose.view == "side" else 1, 3)
	else:
		var sum := 0
		var count := 0
		for p: Vector2i in body:
			if p.y < top + 4:
				sum += p.x
				count += 1
		pose.head = Vector2i(roundi(float(sum) / maxi(count, 1)), top + 6)


static func _small(outfit: Dictionary, pose: Dictionary) -> Dictionary:
	var dots := {}
	var hood: bool = outfit.hair[0] == "suit"
	for p: Vector2i in pose.rope:
		dots[p] = outfit.rope[(p.x + p.y) / 2 % 2]
	if pose.rolling:
		_roll(dots, outfit, pose)
		return dots
	for p: Vector2i in pose.limbs:
		dots[p] = "W" if pose.limbs[p] > 0.5 else "p" if hood else "s"
	for p: Vector2i in pose.body:
		dots[p] = "p" if (p.x * 3 + p.y * 5) % 7 or not outfit.has("seeds") else "w"
	var low := 0
	for p: Vector2i in pose.body:
		low = maxi(low, p.y)
	if hood and pose.view != "back":
		for p: Vector2i in pose.body:
			if absi(p.x - pose.head.x) < 2 and p.y > pose.head.y and p.y < pose.head.y + 3:
				dots[p] = "w"
	var figure := {}
	if outfit.has("sides") and pose.view != "side":
		_stamp(figure, HAIR[outfit.sides][1], Vector2i(-6, HAIR[outfit.sides][0] - 7))
	if outfit.has("sides") and pose.view == "side":
		_stamp(figure, ["hh..", ".hh.", ".hHh", "..Hh", "...h"], Vector2i(4, -4))
	# Only where the body is below the head, not when lying or bent.
	if outfit.get("skirt") and low - pose.head.y > 1:
		_stamp(figure, SKIRT, Vector2i(-6, 0))
	_head(figure, outfit, pose.view, Vector2i(-6, -7))
	for p: Vector2i in figure:
		dots[pose.head + Vector2i(-p.x if pose.flip else p.x, p.y)] = figure[p]
	return dots


# Curled up: the head turns with the ball, a quarter for each frame.
static func _roll(dots: Dictionary, outfit: Dictionary, pose: Dictionary) -> void:
	var ball := {}
	for y in range(-6, 7):
		for x in range(-6, 7):
			if x * x + y * y < 38:
				ball[Vector2i(x, y)] = "q" if x * x + y * y > 28 else "w" if outfit.has("seeds") and (x * 3 + y * 5) % 7 == 0 else "p"
	_head(ball, outfit, "side", Vector2i(-6, -5))
	for p: Vector2i in ball:
		var q := p
		for turn in pose.index % 4:
			q = Vector2i(q.y, -q.x)
		dots[pose.middle + Vector2i(-q.x if pose.flip else q.x, q.y)] = ball[p]


func _init() -> void:
	name = "CuteOutfit"
	add_to_group("unstyled")
	emitting = false
	local_coords = false
	show_behind_parent = true
	amount = 20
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
	var all: Array = _frames.get("%s-%s" % [_keeper.techId, _keeper.skinId], [])
	if all.is_empty():
		emitting = false
		return
	var outfit: Dictionary = OUTFITS[_keeper.techId][int(_keeper.skinId.trim_prefix("skin")) - FIRST]
	var sprite: AnimatedSprite2D = _keeper.keeper_sprite
	emitting = outfit.has("glitter") and sprite.is_visible_in_tree()
	color = Color(Paint.COLOURS[["gold1", "white0"][Time.get_ticks_msec() / 120 % 2]])
	# Some worlds swap the colours' files around; these look the same in every world.
	var frames: SpriteFrames = all[int(_keeper.colorId.trim_prefix("color")) % all.size()]
	if sprite.sprite_frames != frames:
		var animation := sprite.animation
		var frame := sprite.frame
		var progress := sprite.frame_progress
		var playing := sprite.is_playing()
		sprite.sprite_frames = frames
		sprite.animation = animation
		if playing:
			sprite.play(animation)
		sprite.set_frame_and_progress(frame, progress)
