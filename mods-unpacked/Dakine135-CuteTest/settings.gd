extends RefCounted
# The on/off switches, kept on this computer only, and their page in the game's options.

const FILE := "user://cute_reskin.cfg"
const OFF_AT_FIRST := ["silly"]
const SWITCHES := [ # name, label, explanation
	["rocks", "Themed rock layers", "Meadow, cake, candy, sea, night sky and chocolate"],
	["purple", "Purple colors", "The world and the menus in purple"],
	["flowers", "Flowers", "Cave plants bloom in many colors"],
	["gems", "Gold, diamonds and hearts", "Instead of iron, water and cobalt"],
	["enemies", "Cute enemies", "Puppies, foxes, unicorns and other animals"],
	["silly", "Silly enemies", "Ninja turtles, sparky mice, grinning aliens and plumbers instead"],
	["confetti", "Laser confetti", "Instead of sparks"],
]

signal changed(name: String, on: bool)

var _on := {}


func _init() -> void:
	var file := ConfigFile.new()
	file.load(FILE) # none yet: everything is on, except the silly enemies
	for switch in SWITCHES:
		_on[switch[0]] = bool(file.get_value("show", switch[0], switch[0] not in OFF_AT_FIRST))


func is_on(name: String) -> bool:
	return _on[name]


func apply(wanted: Dictionary) -> void:
	var file := ConfigFile.new()
	var new := []
	for name in _on:
		if wanted.get(name, _on[name]) != _on[name]:
			_on[name] = wanted[name]
			new.append(name)
		file.set_value("show", name, _on[name])
	if new.is_empty():
		return
	if file.save(FILE) != OK:
		push_warning("CuteTest: could not save the settings")
	for name in new:
		changed.emit(name, _on[name])


# Adds the page before the panel is ready, so the panel treats it like its own pages.
func add_page(panel: Control) -> void:
	var tabs := panel.find_child("CategoriesList")
	var model := panel.find_child("AccessibilityCategoryButton") as Button
	var pages := panel.find_child("AccessibilityCategory")
	var apply_button := panel.find_child("ButtonApply") as Button
	if not tabs or not model or not pages or not apply_button or panel.has_node("%CuteCategory"):
		push_warning("CuteTest: the game's options have changed, no page for the settings")
		return
	pages = pages.get_parent()

	var tab: Button = model.duplicate(0) # without its signals
	tab.name = "CuteCategoryButton"
	tab.text = "Cute"
	tabs.add_child(tab)
	tab.owner = panel
	tab.pressed.connect(func(): panel._on_CategoryButton_pressed("Cute"))

	var page := VBoxContainer.new()
	page.name = "CuteCategory"
	page.visible = false
	page.add_theme_constant_override("separation", 6)
	pages.add_child(page)
	page.owner = panel
	var title := Label.new()
	title.text = "Cute Reskin"
	title.label_settings = load("res://gui/fontsettings/LargeFontSettings.tres")
	page.add_child(title)
	var boxes := {}
	for switch in SWITCHES:
		var box := CheckBox.new()
		box.text = switch[1]
		box.button_pressed = _on[switch[0]]
		box.toggled.connect(panel.toggleButtonSound)
		page.add_child(box)
		boxes[switch[0]] = box
		var hint := Label.new()
		hint.text = "      " + switch[2]
		hint.label_settings = load("res://gui/fontsettings/SmallFontSettings.tres")
		page.add_child(hint)
	var note := Label.new()
	note.text = "Only changes what you see. Other players choose for themselves."
	note.label_settings = load("res://gui/fontsettings/SmallFontSettings.tres")
	page.add_child(note)
	panel.categories.append("Cute")
	apply_button.pressed.connect(func():
		var wanted := {}
		for name in boxes:
			wanted[name] = boxes[name].button_pressed
		apply.call_deferred(wanted))
