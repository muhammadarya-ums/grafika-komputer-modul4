extends SceneTree
## Lab 3 / A4 -- verifikasi headless di dalam Godot.
## Jalankan:  godot --headless --path godot_project --script res://tools/verify_lab.gd
## Membandingkan angka Godot dengan angka Python (fk.py, ik.py, quaternion.py),
## lalu memuat Main.tscn dan menjalankannya beberapa frame.

var _scene: Node
var _frames := 0


func _sci(x: float) -> String:
	return String.num_scientific(x)


func _max_diff(a: Basis, b: Basis) -> float:
	var m := 0.0
	for i in 3:
		for j in 3:
			m = max(m, abs(a[i][j] - b[i][j]))
	return m


func _angle_between(a: Basis, b: Basis) -> float:
	return rad_to_deg(Quaternion((a.inverse() * b).orthonormalized()).get_angle())


func _euler(p: float, y: float, r: float, order: int) -> Basis:
	return Basis.from_euler(Vector3(deg_to_rad(p), deg_to_rad(y), deg_to_rad(r)), order)


func _initialize() -> void:
	print("Godot ", Engine.get_version_info().string, " | OS ", OS.get_name())

	print("\n[1] FK/IK memakai arm_kinematics.gd")
	var arm = load("res://scripts/arm_kinematics.gd").new()
	var ang: Vector2 = arm.solve_two_bone_ik(3.0, 2.0, Vector2(4, 1))
	print("IK  theta1 = %.2f deg, theta2 = %.2f deg" % [ang.x, ang.y])
	for pose in [Vector2(30, 60), ang]:
		var g1: float = pose.x
		var g2: float = pose.x + pose.y
		var elbow := Vector2(3.0 * cos(deg_to_rad(g1)), 3.0 * sin(deg_to_rad(g1)))
		var hand := elbow + Vector2(2.0 * cos(deg_to_rad(g2)), 2.0 * sin(deg_to_rad(g2)))
		print("FK  (%.2f, %.2f): elbow = (%.3f, %.3f), hand = (%.3f, %.3f)" % [pose.x, pose.y, elbow.x, elbow.y, hand.x, hand.y])
	arm.free()

	print("\n[2] Slerp Godot")
	var q := Quaternion.IDENTITY.slerp(Quaternion(Vector3.UP, deg_to_rad(90.0)), 0.4)
	print("slerp(identity, yaw90, 0.4) (w,x,y,z) = (%.4f, %.4f, %.4f, %.4f), sudut = %.2f deg" % [q.w, q.x, q.y, q.z, rad_to_deg(q.get_angle())])

	print("\n[3] Urutan Euler Godot mana yang sama dengan Python Rz*Ry*Rx ?")
	var py := Basis(Vector3(0, 0, 1), deg_to_rad(10)) * Basis(Vector3(0, 1, 0), deg_to_rad(90)) * Basis(Vector3(1, 0, 0), deg_to_rad(20))
	var names := ["XYZ", "XZY", "YXZ", "YZX", "ZXY", "ZYX"]
	for i in 6:
		print("  EULER_ORDER_%s : selisih = %s" % [names[i], _sci(_max_diff(py, _euler(20, 90, 10, i)))])

	print("\n[4] Gimbal lock pada Node3D.rotation (default EULER_ORDER_YXZ = Ry*Rx*Rz)")
	var o := EULER_ORDER_YXZ
	print("  yaw=90,   pitch-roll=10 : |M(20,90,10)-M(15,90,5)| = %s  <- demo bawaan" % _sci(_max_diff(_euler(20, 90, 10, o), _euler(15, 90, 5, o))))
	print("  pitch=90, yaw-roll=10   : |M(90,20,10)-M(90,15,5)| = %s" % _sci(_max_diff(_euler(90, 20, 10, o), _euler(90, 15, 5, o))))
	print("  pitch=90, yaw-roll=10   : |M(90,20,10)-M(90,10,0)| = %s" % _sci(_max_diff(_euler(90, 20, 10, o), _euler(90, 10, 0, o))))
	print("  pitch=90, yaw+roll=30   : |M(90,20,10)-M(90,10,20)| = %s" % _sci(_max_diff(_euler(90, 20, 10, o), _euler(90, 10, 20, o))))
	print("  roll=90,  pitch-yaw=10  : |M(20,10,90)-M(15,5,90)| = %s" % _sci(_max_diff(_euler(20, 10, 90, o), _euler(15, 5, 90, o))))

	print("\n[5] Uji prediksi Lab 3 (sendi bahu MyArm3Bone, order YXZ)")
	var start := _euler(90, 0, 0, o)                       # pose terkunci
	var target := Basis(Vector3(0, 0, 1), deg_to_rad(10)) * start  # +10 deg di sumbu Z world
	print("  sudut sebenarnya start->target = %.2f deg" % _angle_between(start, target))
	var e: Vector3 = target.get_euler(o)
	print("  Euler target (pitch,yaw,roll) = (%.2f, %.2f, %.2f) deg" % [rad_to_deg(e.x), rad_to_deg(e.y), rad_to_deg(e.z)])
	var e0 := Vector3(deg_to_rad(90), 0, 0)
	var worst_euler := 0.0
	var worst_slerp := 0.0
	var qs := Quaternion(start)
	var qt := Quaternion(target)
	for k in 11:
		var t := k / 10.0
		var geo := Basis(qs.slerp(qt, t))
		var ideal := Basis(Vector3(0, 0, 1), deg_to_rad(10 * t)) * start
		var lin := Basis.from_euler(e0.lerp(e, t), o)
		worst_euler = max(worst_euler, _angle_between(lin, ideal))
		worst_slerp = max(worst_slerp, _angle_between(geo, ideal))
	var mid := Basis.from_euler(e0.lerp(e, 0.5), o)
	print("  t=0.5: Euler-lerp menyimpang %.2f deg dari jalur terpendek; slerp %s deg" % [_angle_between(mid, Basis(qs.slerp(qt, 0.5))), _sci(_angle_between(Basis(qs.slerp(qt, 0.5)), Basis(Vector3(0, 0, 1), deg_to_rad(5)) * start))])
	print("  penyimpangan maksimum sepanjang jalan: Euler-lerp = %.2f deg, slerp = %s deg" % [worst_euler, _sci(worst_slerp)])

	print("\n[6] Muat Main.tscn dan jalankan 240 frame")
	_scene = load("res://scenes/Main.tscn").instantiate()
	root.add_child(_scene)


func _process(_delta: float) -> bool:
	_frames += 1
	if _frames == 240:
		var path := _scene.get_node("CameraPath") as Path3D
		print("  curve: %d titik, awal %s, akhir %s" % [path.curve.point_count, path.curve.get_point_position(0), path.curve.get_point_position(path.curve.point_count - 1)])
		print("  kamera aktif: %s" % root.get_viewport().get_camera_3d().name)
		var my_arm = _scene.get_node("MyArm3Bone")
		my_arm.animate = false
		my_arm._apply(my_arm.local_angles_deg)
		var tip: Vector3 = my_arm.tip_position()
		print("  MyArm3Bone ujung telapak (unit 10 cm) = (%.3f, %.3f)  -> (%.2f, %.2f) cm" % [tip.x, tip.y, tip.x * 10, tip.y * 10])
		var w = _scene.get_node("Walker")
		var gap: float = w.scripted_speed * w._t - w.stride_per_cycle * w.cycle_rate * w._t
		print("  Walker (bug, speed %.1f) t = %.2f s, celah = %.3f m" % [w.scripted_speed, w._t, gap])
		w.sync_speed_to_stride = true
		w._restart()
	if _frames == 480:
		var w = _scene.get_node("Walker")
		var gap: float = w._body.position.x - w.stride_per_cycle * w.cycle_rate * w._t
		print("  Walker (sync_speed_to_stride, speed %.1f) t = %.2f s, celah = %.3f m" % [w.scripted_speed, w._t, gap])
		print("\nSELESAI tanpa error script")
		quit()
	return false
