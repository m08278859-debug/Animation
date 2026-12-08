import bpy, math, os, random
from mathutils import Vector
random.seed(23)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="CYCLES"; s.cycles.samples=12; s.cycles.use_denoising=True
s.render.threads_mode="FIXED"; s.render.threads=4
s.render.resolution_x=1280; s.render.resolution_y=720; s.render.resolution_percentage=100
s.render.fps=24; s.frame_start=1; s.frame_end=144
s.render.image_settings.file_format="FFMPEG"; s.render.ffmpeg.format="MPEG4"; s.render.ffmpeg.codec="H264"; s.render.ffmpeg.constant_rate_factor="MEDIUM"
s.render.filepath=os.environ.get("ANIMATION_OUTPUT","//steve_vs_alex.mp4")
s.view_settings.view_transform="Standard"; s.view_settings.look="Medium High Contrast"
def mat(n,c,metal=0,rough=.55,emit=None,power=0):
 m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
 b=m.node_tree.nodes.get("Principled BSDF"); b.inputs["Base Color"].default_value=(*c,1); b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
 if emit: b.inputs["Emission Color"].default_value=(*emit,1); b.inputs["Emission Strength"].default_value=power
 return m
blue=mat("Steve blue tunic",(.035,.16,.62)); pants=mat("Steve indigo trousers",(.07,.10,.30)); skin=mat("Steve skin",(.64,.40,.25)); hair=mat("Steve dark hair",(.10,.045,.02))
green=mat("Alex green tunic",(.12,.42,.13)); apants=mat("Alex trousers",(.17,.20,.16)); askin=mat("Alex skin",(.76,.51,.32)); orange=mat("Alex copper hair",(.78,.20,.025))
eye=mat("Eyes",(.012,.009,.006)); steel=mat("Sword steel",(.52,.68,.82),.85,.22); gold=mat("Sword bronze",(.72,.39,.08),.7,.25)
stone=mat("Dark basalt",(.055,.075,.10),.15); floor=mat("Slate arena",(.12,.15,.19),.1); trim=mat("Bronze trim",(.38,.22,.08),.65,.3)
fire=mat("Torch glow",(1,.25,.025),emit=(1,.12,.015),power=4); sparkmat=mat("Impact sparks",(.08,.38,1),emit=(.03,.25,1),power=5)
def cube(n,loc,dim,ma,bev=.025,parent=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.name=n; o.dimensions=dim
 bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if ma:o.data.materials.append(ma)
 if bev:
  b=o.modifiers.new("Edge bevel","BEVEL"); b.width=bev; b.segments=2; o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
 if parent:o.parent=parent
 return o
def emp(n,loc,parent=None):
 o=bpy.data.objects.new(n,None); s.collection.objects.link(o); o.location=loc
 if parent:o.parent=parent
 return o
def key(o,f,loc=None,rot=None,scale=None):
 s.frame_set(f)
 if loc is not None:o.location=loc; o.keyframe_insert(data_path="location",frame=f)
 if rot is not None:o.rotation_euler=rot; o.keyframe_insert(data_path="rotation_euler",frame=f)
 if scale is not None:o.scale=scale; o.keyframe_insert(data_path="scale",frame=f)
def smooth(o):
 if o.animation_data and o.animation_data.action:
  for fc in o.animation_data.action.fcurves:
   for p in fc.keyframe_points:p.interpolation="BEZIER"
def fighter(n,x,shirt,trousers,face,hairmat,alex=False):
 root=emp(n+" root",(x,0,0))
 cube(n+" torso",(0,1.48,0),(.78,.88,.42),shirt,parent=root)
 cube(n+" neck",(0,2.02,0),(.24,.18,.24),face,parent=root)
 cube(n+" head",(0,2.42,0),(.62,.62,.58),face,parent=root)
 cube(n+" hair cap",(0,2.75,0),(.65,.16,.61),hairmat,parent=root)
 cube(n+" hair back",(0,2.48,.25),(.61,.46,.12),hairmat,parent=root)
 if alex:
  cube(n+" hair left",(-.30,2.48,.02),(.13,.54,.58),hairmat,parent=root)
  cube(n+" hair right",(.30,2.49,-.02),(.13,.50,.58),hairmat,parent=root)
 cube(n+" eye left",(-.14,2.45,-.296),(.075,.075,.025),eye,.004,root); cube(n+" eye right",(.14,2.45,-.296),(.075,.075,.025),eye,.004,root)
 arms=[]; legs=[]
 for side,sx in (("L",-.49),("R",.49)):
  p=emp(n+" "+side+" arm pivot",(sx,1.88,0),root)
  cube(n+" "+side+" arm",(0,-.38,0),(.27,.80,.30),shirt,parent=p); cube(n+" "+side+" hand",(0,-.76,0),(.27,.18,.30),face,parent=p); arms.append(p)
 for side,sx in (("L",-.22),("R",.22)):
  p=emp(n+" "+side+" leg pivot",(sx,1.08,0),root)
  cube(n+" "+side+" leg",(0,-.40,0),(.32,.82,.36),trousers,parent=p); cube(n+" "+side+" boot",(0,-.82,-.035),(.34,.20,.42),stone,parent=p); legs.append(p)
 sword=emp(n+" sword mount",(0,-.79,-.02),arms[1])
 cube(n+" blade",(0,-.12,-.36),(.13,.94,.09),steel,.01,sword); cube(n+" guard",(0,-.59,-.36),(.46,.10,.13),gold,.01,sword); cube(n+" grip",(0,-.75,-.36),(.12,.25,.12),hairmat,.01,sword)
 return {"root":root,"arms":arms,"legs":legs}
steve=fighter("STEVE",-3,blue,pants,skin,hair); alex=fighter("ALEX",3,green,apants,askin,orange,True)
# Arena geometry
cube("Arena floor",(0,-.22,0),(18,.35,12),floor,.12)
for x in (-7.1,7.1): cube("Side wall",(x,1.3,0),(.35,2.8,10),stone,.06)
for y in (-4.8,4.8): cube("End wall",(0,1.3,y),(14.2,2.8,.35),stone,.06)
for x in (-6,-3,0,3,6): cube("Floor inlay",(x,-.025,0),(.035,.02,9),trim,.004)
for x in (-6,6):
 for y in (-3.8,3.8):
  cube("Pillar",(x,1.3,y),(.72,2.8,.72),stone,.06); cube("Pillar crown",(x,2.78,y),(.92,.18,.92),trim,.03); cube("Torch crystal",(x,3.18,y),(.20,.50,.20),fire,.02)
w=bpy.data.worlds.new("Night arena") if not bpy.data.worlds else bpy.data.worlds[0]
s.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs["Color"].default_value=(.012,.022,.045,1); w.node_tree.nodes["Background"].inputs["Strength"].default_value=.3
def light(n,loc,power,color,size,target):
 d=bpy.data.lights.new(n,"AREA"); d.energy=power; d.color=color; d.shape="DISK"; d.size=size
 o=bpy.data.objects.new(n,d); s.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
light("Cool key",(0,7,-5),1700,(.55,.72,1),8,(0,1,0)); light("Warm rim",(0,5,5),1900,(1,.40,.16),7,(0,1,0))
light("Blue edge",(-5,4,-1),850,(.15,.35,1),4,(-2,1,0)); light("Green edge",(5,4,1),850,(.25,1,.35),4,(2,1,0))
cd=bpy.data.cameras.new("Cinematic camera"); cam=bpy.data.objects.new("Cinematic camera",cd); s.collection.objects.link(cam)
cam.location=(0,6.2,-14.2); cam.rotation_euler=(Vector((0,1.4,0))-cam.location).to_track_quat("-Z","Y").to_euler(); cd.lens=48; s.camera=cam
key(cam,1,loc=(0,6.2,-14.2)); key(cam,72,loc=(0,5.7,-13.6)); key(cam,144,loc=(0,6,-14)); smooth(cam)
# Fighters approach, clash, recoil and reset
for f,sx,ax in [(1,-3,3),(24,-2.3,2.3),(48,-1.45,1.45),(72,-1.25,1.25),(96,-1.65,1.65),(120,-1.4,1.4),(144,-1.55,1.55)]:
 key(steve["root"],f,loc=(sx,0,0)); key(alex["root"],f,loc=(ax,0,0))
for f,sa,aa in [(1,-90,90),(48,-78,78),(72,-90,90),(96,-105,105),(120,-85,85),(144,-90,90)]:
 key(steve["root"],f,rot=(0,math.radians(sa),0)); key(alex["root"],f,rot=(0,math.radians(aa),0))
for f,sr,ar in [(1,-25,-25),(28,-55,-40),(48,-95,-65),(62,35,-100),(72,-80,35),(86,40,-85),(102,-30,20),(120,-70,-70),(144,-20,-20)]:
 key(steve["arms"][1],f,rot=(math.radians(sr),0,math.radians(-20))); key(alex["arms"][1],f,rot=(math.radians(ar),0,math.radians(20)))
for f,a in [(1,10),(48,25),(72,-20),(96,25),(120,-10),(144,10)]:
 key(steve["arms"][0],f,rot=(math.radians(-a),0,0)); key(alex["arms"][0],f,rot=(math.radians(a),0,0))
for ch,phase in ((steve,0),(alex,math.pi)):
 for f in (1,24,48,72,96,120,144):
  v=math.sin(f/24*math.pi+phase)*.32; key(ch["legs"][0],f,rot=(v,0,0)); key(ch["legs"][1],f,rot=(-v,0,0))
for ch in (steve,alex):
 for o in [ch["root"],*ch["arms"],*ch["legs"]]:smooth(o)
# Animated torch pulse adds subtle life to the arena.
for idx, obj in enumerate([o for o in s.objects if o.name == "Torch crystal"]):
    base = obj.scale.copy()
    for frame, factor in [(1,0.94),(12,1.06),(24,0.96),(36,1.08),(48,0.94)]:
        key(obj,frame,scale=(base.x*factor,base.y,base.z*factor))
    # Repeat the pulse across the preview timeline.
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation="BEZIER"
            fc.modifiers.new("CYCLES")

# Spark burst at sword impact
for i in range(24):
 o=cube("Impact spark %02d"%i,(0,1.55,0),(.055,.055,.055),sparkmat if i%2==0 else fire,.006)
 a=i/24*math.tau; r=random.uniform(.45,1.25); end=(math.cos(a)*r,1.55+random.uniform(-.7,.7),math.sin(a)*r); start=67+i%5
 key(o,start,loc=(0,1.55,0),scale=(.05,.05,.05)); key(o,start+9,loc=end,scale=(.012,.012,.012)); key(o,start+17,loc=end,scale=(.001,.001,.001)); smooth(o)
# Compositor glow
s.use_nodes=True; ns=s.node_tree.nodes; ns.clear(); rl=ns.new("CompositorNodeRLayers")
gl=ns.new("CompositorNodeGlare"); gl.glare_type="FOG_GLOW"; gl.quality="MEDIUM"; gl.threshold=1.2
co=ns.new("CompositorNodeComposite"); s.node_tree.links.new(rl.outputs["Image"],gl.inputs["Image"]); s.node_tree.links.new(gl.outputs["Image"],co.inputs["Image"])
s.frame_set(1); out=s.render.filepath
blend=os.path.join(os.path.dirname(os.path.abspath(out)),"steve_vs_alex.blend") if not out.startswith("//") else "//steve_vs_alex.blend"
bpy.ops.wm.save_as_mainfile(filepath=blend); bpy.ops.render.render(animation=True)
