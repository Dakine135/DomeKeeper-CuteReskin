extends Node
# Changes only how things look. No game script is replaced, and nothing is sent over the network.

const FOLDER := "res://mods-unpacked/Dakine135-CuteTest/"
const Paint := preload(FOLDER + "paint.gd")
const Settings := preload(FOLDER + "settings.gd")
const Pink := preload(FOLDER + "pink.gd")
const Monsters := preload(FOLDER + "monsters.gd")
const Gems := preload(FOLDER + "gems.gd")
const Flowers := preload(FOLDER + "flowers.gd")
const Layers := preload(FOLDER + "layers.gd")
const Princess := preload(FOLDER + "princess.gd")
const Outfits := preload(FOLDER + "outfits.gd")
const Confetti := preload(FOLDER + "confetti.gd")

var settings := Settings.new()
var pink := Pink.new()
var monsters := Monsters.new()
var layers := Layers.new()


func _ready() -> void:
	# Before the palettes change: the gold is shaded by the original colours.
	Gems.prepare(Paint.picture("res://systems/style/palettes/palette_1_1.png"))
	Flowers.prepare()
	pink.prepare()
	pink.switch(settings.is_on("purple"))
	Princess.add_outfit()
	for name in ["gems", "flowers"]:
		if settings.is_on(name):
			Paint.show_group(name, true)
	layers.switch(settings.is_on("rocks"))
	monsters.look = _enemy_look()
	settings.changed.connect(_on_changed)
	get_tree().node_added.connect(_on_node_added)


# Everything can change in the middle of a game.
func _on_changed(name: String, on: bool) -> void:
	match name:
		"rocks":
			layers.switch(on)
		"purple":
			pink.switch(on)
		"flowers", "gems":
			Paint.show_group(name, on)
		"enemies", "silly":
			if monsters.look != _enemy_look():
				monsters.look = _enemy_look()
				for node in get_tree().root.find_children("*", "Node2D", true, false):
					if monsters.knows(node):
						monsters.dress(node)
		"confetti":
			for laser in _all("res://content/weapons/laser/laser_variations/visual_laser.gd"):
				if laser.has_node("Confetti"):
					laser.get_node("Confetti").switch(on)


func _enemy_look() -> String:
	return "silly" if settings.is_on("silly") else "cute" if settings.is_on("enemies") else ""


func _all(script: String) -> Array:
	return get_tree().root.find_children("*", "Node2D", true, false).filter(
		func(node): return node.get_script() and node.get_script().resource_path == script)


# Runs before the node's own _ready.
func _on_node_added(node: Node) -> void:
	if monsters.knows(node):
		monsters.dress(node)
		return
	var script: Script = node.get_script()
	if not script:
		return
	match script.resource_path:
		"res://systems/options/OptionsPanel.gd":
			settings.add_page(node)
		"res://stages/loadout/KeeperChoice.gd":
			_fit_in_room.call_deferred(node)
		"res://content/map/Map.gd":
			node.map_ready.connect(layers.dress.bind(node))
		"res://content/map/decorations/BorderDecoration.gd":
			if settings.is_on("flowers"):
				_bloom_soon.call_deferred(node)
		"res://content/map/tile/TileBreakParticles.gd":
			layers.tint(node, "biome_color")
			layers.tint(node, "dust_color")
		"res://content/map/tile/DirtParticle.gd":
			if node.type not in [CONST.IRON, CONST.WATER, CONST.SAND]:
				layers.tint(node, "modulate")
		"res://content/keeper/keeper1/Keeper1.gd":
			node.add_child.call_deferred(Princess.new())
		"res://content/keeper/keeper2/Keeper2.gd", "res://content/keeper/keeper3/Keeper3.gd", "res://content/keeper/keeper4/Keeper4.gd":
			node.add_child.call_deferred(Outfits.new())
		"res://content/weapons/laser/laser_variations/visual_laser.gd":
			_add_confetti.call_deferred(node)


# The room with the outfits is cut out for two rows for each character. With more than six
# outfits, make the frames narrower and put five in a row.
func _fit_in_room(choice: Control) -> void:
	if not is_instance_valid(choice) or not choice.get_parent() is GridContainer:
		return
	var grid: GridContainer = choice.get_parent()
	if grid.get_child_count() <= 6:
		return
	grid.columns = 5
	for part in [choice] + choice.find_children("*", "Control", true, false):
		part.custom_minimum_size.x = minf(part.custom_minimum_size.x, 86)


func _add_confetti(laser: Node2D) -> void:
	if is_instance_valid(laser) and not laser.has_node("Confetti"):
		var confetti := Confetti.new()
		confetti.name = "Confetti"
		confetti.on = settings.is_on("confetti")
		laser.add_child(confetti)


# Plants normally come out bit by bit over the waves, while nobody is near.
# Let each pop open a few seconds after it was planted, also in view.
func _bloom_soon(plant: Node2D) -> void:
	await get_tree().create_timer(randf_range(0.5, 5.0), false).timeout
	if not is_instance_valid(plant) or not plant.is_in_group("growing_decorations"):
		return
	plant.makeVisible()
	plant.scale = Vector2.ZERO
	plant.create_tween().tween_property(plant, "scale", Vector2.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
