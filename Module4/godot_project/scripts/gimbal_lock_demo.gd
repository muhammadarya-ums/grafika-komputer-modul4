@tool
extends Node3D
## Module 4 -- Euler (gimbal lock) vs Quaternion (slerp) side by side.
## (@tool: the cubes are drawn in the editor too, standing still there.)
##
## Lab 3 (perbaikan mahasiswa): versi awal mematok YAW = 90 deg, sesuai urutan
## Python modul (Rz*Ry*Rx, sumbu tengah = Y). Tapi Node3D.rotation di Godot
## memakai urutan default EULER_ORDER_YXZ (Basis = Ry*Rx*Rz), sumbu tengahnya X.
## Diukur dengan tools/verify_lab.gd: pada yaw = 90 selisih matriksnya 8.6e-2
## (TIDAK terkunci); pada PITCH = 90 selisihnya ~4e-8 (terkunci), dan yang
## teramati hanya (yaw - roll). Jadi sekarang pitch yang dipatok.
##
## Kubus Euler: yaw dan roll sama-sama berayun +-30 deg, tapi yaw - roll tetap
## 10 deg -> kubusnya DIAM walau dua angka berubah (satu DOF hilang).
## Kubus quaternion: slerp mulus antara dua orientasi, tidak pernah terkunci.

var _euler_cube: MeshInstance3D
var _quat_cube: MeshInstance3D
var _label: Label3D
var _t := 0.0


func _ready() -> void:
	_euler_cube = _make_cube(Vector3(-2, 1.5, 0), Color(0.9, 0.3, 0.2))
	_quat_cube = _make_cube(Vector3(2, 1.5, 0), Color(0.2, 0.7, 0.9))
	_label = Label3D.new()
	_label.position = Vector3(0, 3.1, 0)
	_label.font_size = 40
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	add_child(_label)
	_set_pose(0.0)


func _make_cube(pos: Vector3, color: Color) -> MeshInstance3D:
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = BoxMesh.new()
	mesh_instance.position = pos
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mesh_instance.material_override = mat
	add_child(mesh_instance)
	return mesh_instance


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return  # show the cubes in the editor, but only spin them while playing
	_t += delta
	_set_pose(_t)


func _set_pose(t: float) -> void:
	# Euler cube (rotation_order default YXZ): pitch pinned at 90 deg.
	var yaw := 30.0 * sin(t)
	var roll := yaw - 10.0  # yaw - roll = 10 deg, constant -> locked, cube stays still
	_euler_cube.rotation = Vector3(deg_to_rad(90.0), deg_to_rad(yaw), deg_to_rad(roll))

	var q0 := Quaternion(Vector3.UP, deg_to_rad(0.0))
	var q1 := Quaternion(Vector3(1, 1, 0).normalized(), deg_to_rad(120.0))
	var s := (sin(t) + 1.0) * 0.5
	_quat_cube.basis = Basis(q0.slerp(q1, s))
	_label.text = "EULER (YXZ) pitch=90  yaw=%.1f  roll=%.1f  -> kubus merah diam\nQUATERNION slerp s=%.2f -> kubus biru berputar mulus" % [yaw, roll, s]
