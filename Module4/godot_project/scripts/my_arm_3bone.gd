@tool
extends Node3D
## Lab 3 (mahasiswa) -- rig sendiri dari primitif Godot: lengan kanan 3-bone
## (bahu -> siku -> pergelangan -> ujung telapak), skala 1 unit = 10 cm.
## Ukuran lengan sendiri: lengan atas 25 cm, lengan bawah 22 cm, telapak 8 cm.
## Tiap bone adalah Node3D anak dari bone sebelumnya; rotation.z-nya adalah
## sudut LOKAL, jadi Godot sendiri yang menyusun transformasi induk->anak
## (FK yang sama dengan fk.py, tapi dikerjakan oleh scene tree).

@export var lengths: PackedFloat32Array = PackedFloat32Array([2.5, 2.2, 0.8])
@export var local_angles_deg: PackedFloat32Array = PackedFloat32Array([45.0, 30.0, -15.0])
@export var animate := true   # siku melambai +-20 deg saat dimainkan

var _joints: Array[Node3D] = []
var _tip: Node3D
var _label: Label3D
var _t := 0.0
const COLORS := [Color(0.2, 0.6, 1.0), Color(1.0, 0.6, 0.1), Color(0.3, 0.8, 0.4)]


func _ready() -> void:
	var parent: Node3D = self
	for i in lengths.size():
		var j := Node3D.new()
		j.position = Vector3.ZERO if i == 0 else Vector3(lengths[i - 1], 0, 0)
		parent.add_child(j)
		var m := MeshInstance3D.new()
		var c := CapsuleMesh.new()
		c.radius = 0.12
		c.height = lengths[i]
		m.mesh = c
		m.rotation.z = -PI / 2          # capsule dibuat sepanjang +Y, putar ke +X
		m.position = Vector3(lengths[i] * 0.5, 0, 0)
		var mat := StandardMaterial3D.new()
		mat.albedo_color = COLORS[i % COLORS.size()]
		m.material_override = mat
		j.add_child(m)
		_joints.append(j)
		parent = j
	_tip = Node3D.new()
	_tip.position = Vector3(lengths[lengths.size() - 1], 0, 0)
	parent.add_child(_tip)
	_label = Label3D.new()
	_label.font_size = 36
	_label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_label.position = Vector3(1.0, -0.8, 0)
	add_child(_label)
	_apply(local_angles_deg)


func _process(delta: float) -> void:
	if Engine.is_editor_hint() or not animate:
		return
	_t += delta
	var a := local_angles_deg.duplicate()
	a[1] += 20.0 * sin(_t * 2.0)
	_apply(a)


func _apply(angles: PackedFloat32Array) -> void:
	for i in _joints.size():
		_joints[i].rotation.z = deg_to_rad(angles[i])
	var tip := to_local(_tip.global_position)
	_label.text = "lengan 3-bone (1 unit = 10 cm)\nujung telapak = (%.3f, %.3f)" % [tip.x, tip.y]


## Posisi ujung telapak (lokal) untuk pengecekan headless.
func tip_position() -> Vector3:
	return to_local(_tip.global_position)
