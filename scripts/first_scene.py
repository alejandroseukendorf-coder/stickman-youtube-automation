
import bpy
import math
from mathutils import Vector

# --------------------------------
# 1. Szene vorbereiten
# --------------------------------

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def make_material(name, color, metallic=0.0, roughness=0.45):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    return mat

black = make_material("Character Black", (0.012, 0.018, 0.03))
white = make_material("Eye White", (1, 1, 1))
blue = make_material("Blue Shirt", (0.025, 0.25, 0.8))
floor_mat = make_material("Floor", (0.12, 0.16, 0.23))

def sphere(name, location, scale, material):
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=32, ring_count=20, location=location
    )
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return obj

def segment(name, start, end, radius, material, parent=None):
    a = Vector(start)
    b = Vector(end)
    direction = b - a

    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20,
        radius=radius,
        depth=direction.length,
        location=(a + b) / 2
    )
    obj = bpy.context.object
    obj.name = name
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = direction.to_track_quat("Z", "Y")
    obj.data.materials.append(material)
    bpy.ops.object.shade_smooth()

    if parent:
        obj.parent = parent

    return obj

# --------------------------------
# 2. Stickman-Figur
# --------------------------------

# Kopf
sphere("Round Black Head", (0, 0, 2.45), (0.48, 0.42, 0.48), black)

# Große weiße Augen
sphere("Left Eye", (-0.17, -0.375, 2.52), (0.115, 0.075, 0.15), white)
sphere("Right Eye", (0.17, -0.375, 2.52), (0.115, 0.075, 0.15), white)

# Pupillen
sphere("Left Pupil", (-0.17, -0.44, 2.51), (0.047, 0.035, 0.07), black)
sphere("Right Pupil", (0.17, -0.44, 2.51), (0.047, 0.035, 0.07), black)

# Körper
segment("Body", (0, 0, 1.35), (0, 0, 2.0), 0.16, blue)

# Beine
segment("Left Leg", (0, 0, 1.4), (-0.25, 0, 0.35), 0.075, black)
segment("Right Leg", (0, 0, 1.4), (0.25, 0, 0.35), 0.075, black)

# Linker Arm
segment("Left Arm", (-0.12, 0, 1.9), (-0.75, 0, 1.55), 0.07, black)

# Rechter Arm mit beweglicher Schulter
shoulder = bpy.data.objects.new("Waving Shoulder", None)
bpy.context.collection.objects.link(shoulder)
shoulder.location = (0.12, 0, 1.9)

waving_arm = segment(
    "Waving Arm",
    (0, 0, 0),
    (0.65, 0, -0.25),
    0.07,
    black,
    parent=shoulder
)

# --------------------------------
# 3. Winken animieren
# --------------------------------

shoulder.rotation_mode = "XYZ"

for frame, angle in [
    (1, -0.4),
    (12, 0.35),
    (24, -0.4),
    (36, 0.35),
    (48, -0.4)
]:
    shoulder.rotation_euler[1] = angle
    shoulder.keyframe_insert(
        data_path="rotation_euler",
        frame=frame
    )

# --------------------------------
# 4. Boden und Umgebung
# --------------------------------

bpy.ops.mesh.primitive_plane_add(
    size=200,
    location=(0, 0, 0)
)
floor = bpy.context.object
floor.name = "Environment Floor"
floor.data.materials.append(floor_mat)

# --------------------------------
# 5. Kamera
# --------------------------------

bpy.ops.object.camera_add(location=(4.5, -8, 3.2))
camera = bpy.context.object
direction = Vector((0, 0, 1.5)) - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.lens = 50
bpy.context.scene.camera = camera

# --------------------------------
# 6. Beleuchtung
# --------------------------------

bpy.ops.object.light_add(
    type="AREA",
    location=(1, -4, 6)
)
light = bpy.context.object
light.data.energy = 650
light.data.shape = "DISK"
light.data.size = 5

bpy.ops.object.light_add(
    type="AREA",
    location=(-4, 1, 3)
)
fill = bpy.context.object
fill.data.energy = 300
fill.data.size = 4

# --------------------------------
# 7. Animationseinstellungen
# --------------------------------

scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 48
scene.render.fps = 24
scene.frame_set(1)

scene.render.resolution_x = 1280
scene.render.resolution_y = 720
scene.render.resolution_percentage = 100

print("STICKMAN SCENE CREATED SUCCESSFULLY")
