extends SceneTree
## Ambil screenshot scene untuk lampiran laprak (perlu jendela, BUKAN --headless).
## godot --path godot_project --script res://tools/capture.gd -- <folder_output>

var _scene: Node
var _f := 0
var _out := ""
var _cam: Camera3D
var _shots := []   # [frame, nama, fungsi-setup]


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out = args[0] if args.size() > 0 else OS.get_user_data_dir()
	root.size = Vector2i(1280, 720)
	_scene = load("res://scenes/Main.tscn").instantiate()
	root.add_child(_scene)
	_cam = Camera3D.new()
	_scene.add_child(_cam)
	_shots = [
		[40, "G2_path_camera", _use_path_cam],
		[80, "G1_overview", _use_overview],
		[280, "G3_arm_fk", _arm_fk],
		[310, "G4_arm_ik", _arm_ik],
		[340, "G5_my_arm_3bone", _my_arm],
		[370, "G6_gimbal_t0", _gimbal.bind(0.0)],
		[400, "G7_gimbal_t1", _gimbal.bind(1.3)],
		[420, "G8_walker_bug_prep", _walker_restart],
		[660, "G8_walker_bug", _walker_view],
		[680, "G9_walker_fixed_prep", _walker_fix],
		[920, "G9_walker_fixed", _walker_view],
	]


func _only(keep: Array) -> void:
	for n in ["Arm", "MyArm3Bone", "GimbalLockDemo", "Walker"]:
		_scene.get_node(n).visible = keep.is_empty() or n in keep


func _look(pos: Vector3, at: Vector3) -> void:
	_cam.position = pos
	_cam.look_at(at, Vector3.UP)
	_cam.make_current()


func _use_overview() -> void:
	_only([])
	var c := _scene.get_node("OverviewCamera") as Camera3D
	c.position = Vector3(0.5, 5.0, 10.5)
	c.look_at(Vector3(0, 1.8, 2.5), Vector3.UP)
	c.make_current()


func _use_path_cam() -> void:
	(_scene.get_node("CameraPath/PathFollow3D/PathCamera") as Camera3D).make_current()


func _arm_fk() -> void:
	var arm = _scene.get_node("Arm")
	arm._apply_fk(30.0, 60.0)
	_only(["Arm"])
	_look(Vector3(-6.0, 1.6, 9.5), Vector3(-6.0, 1.4, 3.6))


func _arm_ik() -> void:
	var arm = _scene.get_node("Arm")
	var a: Vector2 = arm.solve_two_bone_ik(3.0, 2.0, Vector2(4, 1))
	arm._apply_fk(a.x, a.y)


func _my_arm() -> void:
	var m = _scene.get_node("MyArm3Bone")
	m.animate = false
	m._apply(m.local_angles_deg)
	_only(["MyArm3Bone"])
	_look(Vector3(4.9, 2.3, 8.5), Vector3(4.9, 2.2, 3.5))


func _gimbal(t: float) -> void:
	var g = _scene.get_node("GimbalLockDemo")
	g.set_process(false)
	g._set_pose(t)
	_only(["GimbalLockDemo"])
	_look(Vector3(0, 2.3, 11.5), Vector3(0, 2.0, 6.5))


func _walker_view() -> void:
	_only(["Walker"])
	_look(Vector3(-1.8, 2.0, 10.0), Vector3(-1.8, 0.6, 4.6))


func _walker_restart() -> void:
	var w = _scene.get_node("Walker")
	w.sync_speed_to_stride = false
	w.scripted_speed = 1.5
	w._restart()


func _walker_fix() -> void:
	var w = _scene.get_node("Walker")
	w.sync_speed_to_stride = true
	w._restart()


func _process(_delta: float) -> bool:
	_f += 1
	for s in _shots:
		if s[0] == _f:
			s[2].call()
		elif s[0] + 3 == _f and not String(s[1]).ends_with("_prep"):
			var img := root.get_texture().get_image()
			img.save_png(_out.path_join(String(s[1]) + ".png"))
			print("saved ", s[1])
	if _f > 930:
		quit()
	return false
