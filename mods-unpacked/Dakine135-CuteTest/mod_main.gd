extends Node
# Changes only how things look. No game script is replaced, and nothing is sent over the network.

const Pink := preload("res://mods-unpacked/Dakine135-CuteTest/pink.gd")
const Puppy := preload("res://mods-unpacked/Dakine135-CuteTest/puppy.gd")
const Paint := preload("res://mods-unpacked/Dakine135-CuteTest/paint.gd")
const Gems := preload("res://mods-unpacked/Dakine135-CuteTest/gems.gd")
const Flowers := preload("res://mods-unpacked/Dakine135-CuteTest/flowers.gd")
const Layers := preload("res://mods-unpacked/Dakine135-CuteTest/layers.gd")
const Princess := preload("res://mods-unpacked/Dakine135-CuteTest/princess.gd")
const Confetti := preload("res://mods-unpacked/Dakine135-CuteTest/confetti.gd")

var pink := Pink.new()
var puppy := Puppy.new()
var layers := Layers.new()


func _ready() -> void:
	# Before the palettes change: the gold is shaded by the original colours.
	Gems.replace_all(Paint.picture("res://systems/style/palettes/palette_1_1.png"))
	Flowers.replace_all()
	pink.recolour_palettes()
	Princess.add_outfit()
	get_tree().node_added.connect(_on_node_added)


# Runs before the node's own _ready.
func _on_node_added(node: Node) -> void:
	var script: Script = node.get_script()
	if not script:
		return
	match script.resource_path:
		"res://content/monster/walker/Walker.gd":
			puppy.dress(node)
		"res://content/map/Map.gd":
			node.map_ready.connect(layers.dress.bind(node))
		"res://content/map/decorations/BorderDecoration.gd":
			_bloom_soon.call_deferred(node)
		"res://content/map/tile/TileBreakParticles.gd":
			layers.tint(node, "biome_color")
			layers.tint(node, "dust_color")
		"res://content/map/tile/DirtParticle.gd":
			if node.type not in [CONST.IRON, CONST.WATER, CONST.SAND]:
				layers.tint(node, "modulate")
		"res://content/keeper/keeper1/Keeper1.gd":
			node.add_child.call_deferred(Princess.new())
		"res://content/weapons/laser/laser_variations/visual_laser.gd":
			_add_confetti.call_deferred(node)


func _add_confetti(laser: Node2D) -> void:
	if is_instance_valid(laser) and not laser.has_node("Confetti"):
		var confetti := Confetti.new()
		confetti.name = "Confetti"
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
