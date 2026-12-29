import bpy, math, os, wave, struct
from mathutils import Vector
from pathlib import Path

OUT=Path(os.environ.get("OUTPUT_DIR","output")); OUT.mkdir(parents=True,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE"; s.eevee.taa_render_samples=16  # quality/performance balance for daily free-tier cloud renders
s.render.resolution_x=720; s.render.resolution_y=1280; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=max(48,min(240,int(os.environ.get("RENDER_FRAMES","192"))))
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"
s.world.color=(0.006,0.012,0.024)
s.view_settings.view_transform="AgX"

def material(n,c,metal=0,rough=.35,emission=None):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF"); p.inputs["Base Color"].default_value=(*c,1); p.inputs["Metallic"].default_value=metal; p.inputs["Roughness"].default_value=rough
 if emission: p.inputs["Emission Color"].default_value=(*emission,1); p.inputs["Emission Strength"].default_value=2.2
 return m
titan=material("Titanium",(.19,.27,.34),.88,.22)
black=material("Ceramic graphite",(.012,.025,.04),.7,.25)
copper=material("Copper alloy",(.65,.22,.055),.82,.2)
cyan=material("Charged intake air",(.015,.42,.8),.2,.22,(.01,.35,.9))
white=material("Type white",(.82,.92,1),.05,.3,(.6,.8,1))
red=material("Hot exhaust",(.9,.12,.025),.2,.25,(1,.07,.01))

def smooth(obj):
 if obj.type=="MESH":
  for p in obj.data.polygons:p.use_smooth=True
 return obj
def cyl(n,loc,r,depth,mat,rot=(0,0,0),verts=96):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
 o=bpy.context.object;o.name=n;o.data.materials.append(mat);smooth(o);return o
def torus(n,loc,major,minor,mat,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,major_segments=96,minor_segments=16,location=loc,rotation=rot)
 o=bpy.context.object;o.name=n;o.data.materials.append(mat);smooth(o);return o
def sphere(n,loc,scale,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=loc)
 o=bpy.context.object;o.name=n;o.scale=scale;o.data.materials.append(mat);smooth(o);return o

# Vertical hero composition: a stylised cutaway turbocharger.
axis=(math.pi/2,0,0)
torus("Compressor outer machined rim",(0,0,0),1.42,.16,titan,axis)
torus("Inner copper seal",(0,-.04,0),1.18,.055,copper,axis)
cyl("Central turbine hub",(0,-.03,0),.32,.62,titan,axis)
cyl("Front hub cap",(0,-.39,0),.23,.12,copper,axis)
# Radial compressor blades in the front plane, with curved-looking tapered blades.
for i in range(11):
 a=2*math.pi*i/11
 x=math.cos(a); z=math.sin(a)
 blade=sphere("Curved compressor blade",(x*.77,-.28,z*.77),(.48,.075,.13),titan)
 blade.rotation_euler[1]=-a
 blade.rotation_euler[2]=a+.28
# rear turbine and exhaust ring
torus("Rear turbine housing",(0,.38,0),.92,.17,black,axis)
torus("Hot exhaust rim",(0,.40,0),.73,.045,red,axis)
cyl("Rear shaft",(0,.47,0),.16,.85,copper,axis)
# Smooth, continuous airflow paths replace the earlier loop-shaped placeholder rings.
def airflow(name, points, mat, bevel):
 cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.resolution_u=32
 cu.bevel_depth=bevel; cu.bevel_resolution=5
 sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(points)-1)
 for bp,co in zip(sp.bezier_points,points):
  bp.co=co; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
 ob=bpy.data.objects.new(name,cu); s.collection.objects.link(ob); ob.data.materials.append(mat)
 return ob
airflow("Blue compressed intake stream",[(-2.55,-.12,-.55),(-2.15,-.16,-.28),(-1.85,-.18,.18),(-1.48,-.2,.36)],cyan,.035)
airflow("Red exhaust stream",[(2.55,.28,-.38),(2.18,.3,-.12),(1.88,.32,.28),(1.5,.34,.48)],red,.035)
# Machined fasteners around the compressor housing.
for i in range(8):
 a=math.tau*i/8
 sphere("Copper housing fastener",(1.36*math.cos(a),-.08,1.36*math.sin(a)),(.065,.065,.065),copper)
# mount plinth
cyl("Display pedestal",(0,0,-1.72),1.08,.18,black)
torus("Pedestal accent",(0,0,-1.62),.93,.035,cyan)

# Camera and studio lighting
bpy.ops.object.camera_add(location=(4.8,-8.7,3.8))
cam=bpy.context.object; cam.rotation_euler=(Vector((0,0,-.05))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.lens=52;s.camera=cam
# Slow cinematic push-in so the turbine is not a single frozen camera shot.
cam.keyframe_insert(data_path="location",frame=1)
cam.keyframe_insert(data_path="rotation_euler",frame=1)
cam.location=Vector((3.7,-9.3,2.8))
cam.rotation_euler=(Vector((0,0,-.05))-cam.location).to_track_quat("-Z","Y").to_euler()
cam.keyframe_insert(data_path="location",frame=s.frame_end)
cam.keyframe_insert(data_path="rotation_euler",frame=s.frame_end)
# Blender's default Bezier interpolation gives the camera move a smooth ease-in/out.
def area(n,loc,power,color,size,target=(0,0,0)):
 bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=n;l.data.energy=power;l.data.color=color;l.data.shape="DISK";l.data.size=size
 l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
area("Cool key",(-4,-5,6),1500,(.34,.68,1),5)
area("Warm rim",(4,2,4),1900,(1,.27,.08),4)
area("Top strip",(0,1,6),1100,(.55,.8,1),3)
area("Front fill",(1,-6,-1),700,(.2,.45,1),4)

# camera-facing typography
def text_obj(body,loc,size,mat,name):
 cu=bpy.data.curves.new(name,"FONT");cu.body=body;cu.align_x="CENTER";cu.align_y="CENTER";cu.extrude=.002;cu.bevel_depth=.001
 ob=bpy.data.objects.new(name,cu);s.collection.objects.link(ob);ob.location=loc
 ob.rotation_euler=cam.rotation_euler;ob.data.size=size;ob.data.materials.append(mat);return ob
# Text positioned in camera view using camera local basis
q=cam.rotation_euler.to_quaternion(); right=q@Vector((1,0,0)); up=q@Vector((0,1,0)); forward=q@Vector((0,0,-1))
center=Vector((0,0,0))
def screenpos(x,y,dist=4.2):return cam.location+forward*dist+right*x+up*y
text_obj("TURBOCHARGER",(screenpos(0,2.25)),.31,white,"Headline")
text_obj("HOW AIR BECOMES POWER",(screenpos(0,1.88)),.115,cyan,"Subtitle")
text_obj("INTAKE  →  COMPRESS  →  BOOST",(screenpos(0,-2.15)),.13,white,"Process")
text_obj("GATISJONAKS MECHANIC",(screenpos(0,-2.48)),.105,copper,"Brand")
# Animated turbine spin
for ob in [o for o in s.objects if "blade" in o.name.lower()]:
 ob.keyframe_insert(data_path="rotation_euler",frame=1)
 ob.rotation_euler[1]+=math.tau*2
 ob.keyframe_insert(data_path="rotation_euler",frame=s.frame_end)
# animate flow pulses
for ob in [o for o in s.objects if "flow" in o.name.lower()]:
 ob.keyframe_insert(data_path="scale",frame=1);ob.scale*=1.22;ob.keyframe_insert(data_path="scale",frame=72);ob.scale/=1.22;ob.keyframe_insert(data_path="scale",frame=144)
s.render.filepath=str(OUT/"turbo-air-power.mp4")
s.render.image_settings.media_type="VIDEO"
s.render.image_settings.file_format="FFMPEG";s.render.ffmpeg.format="MPEG4";s.render.ffmpeg.codec="H264";s.render.ffmpeg.constant_rate_factor="MEDIUM";s.render.ffmpeg.audio_codec="AAC"
s.render.image_settings.color_mode="RGB"
bpy.ops.render.render(animation=True)
print("VIDEO_RENDERED",s.render.filepath)
