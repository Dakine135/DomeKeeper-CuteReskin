extends CPUParticles2D
# Confetti where the laser hits, in place of the game's sparks.

const COLOURS := ["ff5fa2", "ffd84d", "6fd6ff", "8ee58a", "c79bff", "ffffff"]

var on := true
var _sparks: Node2D
var _hit: Node2D


func _init() -> void:
	add_to_group("unstyled") # keeps the game from recolouring it
	emitting = false
	local_coords = false
	amount = 90
	lifetime = 1.1
	randomness = 0.4
	direction = Vector2.UP
	spread = 180.0
	gravity = Vector2(0, 130)
	initial_velocity_min = 30.0
	initial_velocity_max = 95.0
	damping_min = 20.0
	damping_max = 40.0
	angle_max = 360.0
	angular_velocity_min = -400.0
	angular_velocity_max = 400.0
	z_index = 5
	var paper := Image.create(4, 3, false, Image.FORMAT_RGBA8)
	paper.fill(Color.WHITE)
	texture = ImageTexture.create_from_image(paper)
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var ramp := Gradient.new()
	ramp.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
	ramp.offsets = range(COLOURS.size()).map(func(i): return float(i) / COLOURS.size())
	ramp.colors = COLOURS.map(func(c): return Color(c))
	color_initial_ramp = ramp


func _ready() -> void:
	_sparks = get_parent().get_node("HitParticles")
	_hit = get_parent().get_node("HitEffect")
	switch(on)


func switch(to: bool) -> void:
	on = to
	visible = on
	_sparks.self_modulate.a = 0.0 if on else 1.0


func _process(_delta: float) -> void:
	position = _hit.position
	emitting = on and _sparks.emitting
