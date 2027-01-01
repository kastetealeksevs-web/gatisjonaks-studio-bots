import bpy, math, os
from mathutils import Vector

OUT = os.environ.get("OUTPUT_DIR", "output")
FRAMES = int(os.environ.get("RENDER_FRAMES", "720"))
os.makedirs(OUT, exist_ok=True)

bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for block in bpy.data.materials:
    bpy.data.materials.remove(block)

def mat(name, color, rough=0.65, metallic=0.0, emission=0.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metallic
    if emission:
        bs.inputs["Emission Color"].default_value=(*color,1)
        bs.inputs["Emission Strength"].default_value=emission
    return m

fur=mat("Soft moonlit silver fur",(0.48,0.55,0.62),0.88)
belly=mat("Warm white belly",(0.88,0.91,0.94),0.9)
inner=mat("Soft rose inner ears",(0.85,0.38,0.46),0.8)
eye=mat("Deep blue eyes",(0.018,0.12,0.28),0.18)
glint=mat("Eye glints",(1.0,0.98,0.9),0.12,emission=0.4)
nosemat=mat("Tiny rose nose",(0.95,0.36,0.47),0.35)
scarfmat=mat("Blue scarf",(0.04,0.32,0.72),0.42)
grass=mat("Velvet meadow",(0.035,0.16,0.13),0.95)
hillmat=mat("Soft hill",(0.06,0.25,0.19),0.9)
tree_mat=mat("Distant tree",(0.025,0.09,0.10),0.95)
moonmat=mat("Moonlight",(0.92,0.92,0.72),0.35,emission=1.5)
star_mats=[mat("Star gold",(1.0,0.67,0.2),0.25,emission=2.8),mat("Star pearl",(0.55,0.78,1.0),0.25,emission=2.0)]
flower_mat=mat("Flower petals",(0.95,0.55,0.7),0.5)
leafmat=mat("Flower leaves",(0.12,0.4,0.22),0.8)

def uv(name, loc, scale, material, parent=None, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth=True
    if parent: o.parent=parent
    return o

def cylinder(name, loc, radius, depth, material):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=radius, depth=depth, location=loc)
    o=bpy.context.object; o.name=name; o.data.materials.append(material)
    bevel=o.modifiers.new("Soft rounded edges","BEVEL"); bevel.width=0.12; bevel.segments=3
    o.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return o

def key(obj, frame, prop="location"):
    obj.keyframe_insert(data_path=prop, frame=frame)

# World and soft cinematic lighting
world=bpy.data.worlds.new("Deep blue bedtime sky") if not bpy.data.worlds else bpy.data.worlds[0]
bpy.context.scene.world=world
world.use_nodes=True
world.node_tree.nodes["Background"].inputs[0].default_value=(0.008,0.018,0.065,1)
world.node_tree.nodes["Background"].inputs[1].default_value=0.35

bpy.ops.object.light_add(type="AREA", location=(-4,-6,8))
keylight=bpy.context.object; keylight.name="Soft moon key"; keylight.data.energy=900; keylight.data.shape="DISK"; keylight.data.size=7
keylight.rotation_euler=(math.radians(22),0,math.radians(-18))
bpy.ops.object.light_add(type="AREA", location=(4,2,6))
rim=bpy.context.object; rim.name="Cool sky rim"; rim.data.energy=650; rim.data.color=(0.35,0.55,1.0); rim.data.size=5
rim.rotation_euler=(math.radians(25),0,math.radians(155))
bpy.ops.object.light_add(type="AREA", location=(0,-4,2))
fill=bpy.context.object; fill.name="Gentle face fill"; fill.data.energy=250; fill.data.size=4
fill.rotation_euler=(0,0,0)

# Meadow and curved distant hills
cylinder("Meadow base",(0,0,-0.38),7,0.55,grass)
uv("Back hill", (0,3.2,0.05),(7,1.5,1.1),hillmat)
for x,z,s in [(-3.2,1.2,1.0),(-2.7,1.5,.8),(3.1,1.3,.9),(3.8,1.7,1.0)]:
    uv("Rounded distant tree",(x,2.4,z),(s*.65,.55,s),tree_mat)
    cylinder("Tree trunk",(x,2.4,z-.8),.12,.8,tree_mat)

# Moon
uv("Gentle moon",(2.15,1.4,5.5),(.72,.25,.72),moonmat,seg=48,rings=32)
for x,z in [(1.95,5.72),(2.32,5.35),(2.0,5.3)]:
    uv("Moon crater",(x,1.12,z),(.09,.025,.07),mat("Moon crater shade",(0.58,0.61,0.54),0.8))

# Stars with staggered glow/scale
stars=[]
positions=[(-1.75,4.35),(-.75,4.85),(.35,4.25),(1.2,4.8),(-2.2,5.35),(.55,5.55)]
for i,(x,z) in enumerate(positions):
    o=uv("Star %02d"%i,(x,1.0,z),(.11,.08,.11),star_mats[i%2],seg=20,rings=12)
    stars.append(o)
    start=[145,205,265,325,380,430][i]
    o.scale=(0.001,)*3; key(o, start-8); o.scale=(1.0,)*3; key(o,start); o.scale=(1.2,)*3; key(o,start+8); o.scale=(1.0,)*3; key(o,start+16)
    o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value=2.8

# Tiny floating fireflies
for i in range(10):
    x=-2.7+(i%5)*1.25; z=.65+(i%3)*.35
    f=uv("Firefly %02d"%i,(x,-.4,z),(.035,.035,.035),star_mats[i%2],seg=12,rings=8)
    f.location.z=z; key(f,1); f.location.z=z+.18; key(f,180+i*5); f.location.z=z; key(f,360+i*5)

# Bunny root and soft stylised character
root=bpy.data.objects.new("Bunny motion root",None); bpy.context.collection.objects.link(root); root.location=(-1.5,-.35,0)
body=uv("Bunny body",(0,0,.92),(.55,.43,.72),fur,root)
uv("Bunny belly",(0,-.365,.9),(.36,.12,.49),belly,root)
head=uv("Bunny head",(0,-.02,1.83),(.66,.53,.62),fur,root)
# ears, inner ear details
earL=uv("Left ear",(-.34,.0,2.55),(.19,.16,.68),fur,root); earL.rotation_euler[1]=-.18
earR=uv("Right ear",(.34,.0,2.58),(.19,.16,.72),fur,root); earR.rotation_euler[1]=.18
uv("Left ear pink",(-.34,-.143,2.56),(.105,.045,.48),inner,root)
uv("Right ear pink",(.34,-.143,2.59),(.105,.045,.5),inner,root)
# eyes and glints
for x in (-.25,.25):
    uv("Blue eye",(x,-.485,1.92),(.105,.065,.13),eye,root)
    uv("Eye sparkle",(x-.025,-.545,1.97),(.032,.018,.04),glint,root,seg=16,rings=10)
uv("Nose",(0,-.555,1.75),(.09,.06,.065),nosemat,root)
uv("Muzzle left",(-.1,-.51,1.68),(.15,.09,.11),belly,root)
uv("Muzzle right",(.1,-.51,1.68),(.15,.09,.11),belly,root)
# scarf ring and loose tail
uv("Blue scarf collar",(0,-.02,1.27),(.51,.43,.17),scarfmat,root)
uv("Scarf knot",(.38,-.3,1.27),(.15,.12,.15),scarfmat,root)
tail=uv("Cotton tail",(-.52,.23,.78),(.2,.2,.2),belly,root)
# arms and paws
armL=uv("Left arm",(-.49,-.02,1.17),(.17,.18,.42),fur,root); armL.rotation_euler[1]=-.5
armR=uv("Right arm",(.49,-.03,1.18),(.17,.18,.42),fur,root); armR.rotation_euler[1]=.5
pawL=uv("Left paw",(-.54,-.08,.88),(.2,.19,.16),belly,root)
pawR=uv("Right paw",(.56,-.1,.9),(.2,.19,.16),belly,root)

# Bunny motion: enters, hops, watches stars, then waves
root.location=(-2.1,-.35,0); key(root,1)
root.location=(-1.0,-.35,0); key(root,90)
root.location=(-.75,-.35,0); key(root,170)
root.location=(-.75,-.35,0); key(root,500)
root.location=(-.75,-.35,0); key(root,720)
for f,z in [(1,0),(35,.48),(60,0),(90,.3),(120,0),(160,.12),(190,0)]:
    root.location.z=z; key(root,f)
head.rotation_euler[1]=0; key(head,1,"rotation_euler")
head.rotation_euler[1]=-.18; key(head,120,"rotation_euler")
head.rotation_euler[1]=.16; key(head,210,"rotation_euler")
head.rotation_euler[1]=0; key(head,330,"rotation_euler")
# raise right paw for a slow goodnight wave
armR.rotation_euler[1]=.5; key(armR,500,"rotation_euler")
armR.rotation_euler[1]=-.9; key(armR,545,"rotation_euler")
armR.rotation_euler[1]=-.45; key(armR,575,"rotation_euler")
armR.rotation_euler[1]=-.9; key(armR,605,"rotation_euler")
armR.rotation_euler[1]=.5; key(armR,650,"rotation_euler")

# Flowers in foreground
for x in (-2.4,2.7):
    cylinder("Flower stem",(x,-.2,.35),.035,.7,leafmat)
    for i in range(5):
        a=i*math.tau/5
        uv("Petal",(x+.13*math.cos(a),-.2+.02*math.sin(a),.72),(.13,.1,.1),flower_mat,seg=16,rings=10)
    uv("Flower centre",(x,-.23,.73),(.09,.08,.09),moonmat,seg=16,rings=10)

# A soft cloud passes in front of a few stars for a hide-and-seek beat.
cloudmat=mat("Cloud soft lavender",(0.55,0.68,0.82),0.95)
cloudroot=bpy.data.objects.new("Passing cloud",None); bpy.context.collection.objects.link(cloudroot)
cloudparts=[]
for loc,scale in [((0,0,0),(.62,.2,.32)),((-.42,0,-.05),(.4,.2,.25)),((.38,0,-.02),(.38,.2,.27)),((.05,0,.2),(.42,.2,.27))]:
    cloudparts.append(uv("Cloud puff",loc,scale,cloudmat,cloudroot))
cloudroot.location=(-3.5,.15,4.55); key(cloudroot,390)
cloudroot.location=(.0,.15,4.55); key(cloudroot,500)
cloudroot.location=(3.5,.15,4.55); key(cloudroot,575)

# Camera
bpy.ops.object.camera_add(location=(0,-15,3.2))
cam=bpy.context.object; cam.name="Bedtime meadow camera"
target=Vector((0,0,2.7)); cam.rotation_euler=(target-Vector(cam.location)).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=8.6
bpy.context.scene.camera=cam
cam.data.ortho_scale=8.9; cam.data.keyframe_insert(data_path="ortho_scale",frame=1)
cam.data.ortho_scale=8.45; cam.data.keyframe_insert(data_path="ortho_scale",frame=360)
cam.data.ortho_scale=8.8; cam.data.keyframe_insert(data_path="ortho_scale",frame=720)

scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.eevee.taa_render_samples=16
scene.render.resolution_x=720
scene.render.resolution_y=1280
scene.render.resolution_percentage=100
scene.render.fps=24
scene.frame_start=1
scene.frame_end=FRAMES-1
scene.render.image_settings.media_type="VIDEO"
scene.render.image_settings.file_format="FFMPEG"
scene.render.ffmpeg.format="MPEG4"
scene.render.ffmpeg.codec="H264"
scene.render.ffmpeg.constant_rate_factor="MEDIUM"
scene.render.ffmpeg.ffmpeg_preset="GOOD"
scene.render.filepath=os.path.join(OUT,"kid-bunny-stars-visual.mp4")
scene.view_settings.view_transform="AgX"
scene.render.image_settings.color_mode="RGB"
scene.camera.data.lens=50
scene.frame_set(1)
bpy.ops.render.render(animation=True)
print("KID_BUNNY_RENDERED",scene.render.filepath)
