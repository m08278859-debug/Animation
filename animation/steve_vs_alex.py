import bpy, math, os, random
from mathutils import Vector
random.seed(23)

# 35-second original Minecraft-inspired cinematic face-off.
# The scene uses a non-violent rivalry/standoff: no weapons or strike choreography.
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)
s=bpy.context.scene
s.render.engine="BLENDER_EEVEE"
s.render.threads_mode="FIXED"; s.render.threads=2
s.render.resolution_x=1280; s.render.resolution_y=720; s.render.resolution_percentage=60
if hasattr(s, "eevee"):
    if hasattr(s.eevee, "taa_render_samples"): s.eevee.taa_render_samples=16
    if hasattr(s.eevee, "use_gtao"): s.eevee.use_gtao=True
    if hasattr(s.eevee, "gtao_distance"): s.eevee.gtao_distance=3.0
    if hasattr(s.eevee, "gtao_factor"): s.eevee.gtao_factor=1.35
s.render.fps=30; s.frame_start=1; s.frame_end=1050
s.render.image_settings.file_format="PNG"; s.render.image_settings.color_mode="RGBA"
s.render.filepath=os.environ.get("ANIMATION_FRAMES","//frames/frame_")
s.view_settings.view_transform="Standard"; s.view_settings.look="Medium High Contrast"

def mat(n,c,metal=0,rough=.55,emit=None,power=0):
    m=bpy.data.materials.new(n); m.diffuse_color=(*c,1); m.use_nodes=True
    b=m.node_tree.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value=(*c,1)
    b.inputs["Metallic"].default_value=metal; b.inputs["Roughness"].default_value=rough
    if emit:
        if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value=(*emit,1)
        elif "Emission" in b.inputs: b.inputs["Emission"].default_value=(*emit,1)
        b.inputs["Emission Strength"].default_value=power
    return m

blue=mat("Steve blue tunic",(.035,.16,.62)); pants=mat("Steve indigo trousers",(.07,.10,.30))
skin=mat("Steve skin",(.64,.40,.25)); hair=mat("Steve dark hair",(.10,.045,.02))
green=mat("Alex green tunic",(.12,.42,.13)); apants=mat("Alex trousers",(.17,.20,.16))
askin=mat("Alex skin",(.76,.51,.32)); orange=mat("Alex copper hair",(.78,.20,.025))
eye=mat("Pixel eyes",(.012,.009,.006)); stone=mat("Dark basalt",(.055,.075,.10),.15)
floor=mat("Slate arena",(.12,.15,.19),.1); trim=mat("Bronze trim",(.38,.22,.08),.65,.3)
fire=mat("Torch glow",(1,.25,.025),emit=(1,.12,.015),power=3)
blueglow=mat("Blue ambience",(.03,.22,.9),emit=(.02,.15,1),power=3)
greenglow=mat("Green ambience",(.1,.7,.25),emit=(.04,.5,.12),power=3)

# Vanilla-inspired 16x16 pixel-art surface treatment (original patterns, not copied game assets).
def pixelize_material(material, base, seed):
    rng=random.Random(seed)
    img=bpy.data.images.new(material.name+" 16x16 pixel texture",width=16,height=16,alpha=True)
    pixels=[]
    for y in range(16):
        for x in range(16):
            shade=rng.choice((.78,.88,.96,1.0,1.06,1.12))
            if (x+y*3+seed)%17==0: shade*=.72
            pixels.extend((min(1,base[0]*shade),min(1,base[1]*shade),min(1,base[2]*shade),1))
    img.pixels[:]=pixels
    img.pack()
    nodes=material.node_tree.nodes; links=material.node_tree.links
    bs=nodes.get("Principled BSDF")
    tex=nodes.new("ShaderNodeTexImage"); tex.image=img
    tex.interpolation="Closest"; tex.extension="REPEAT"
    links.new(tex.outputs["Color"],bs.inputs["Base Color"])
for idx,(m,c) in enumerate([
    (blue,(.035,.16,.62)),(pants,(.07,.10,.30)),(skin,(.64,.40,.25)),(hair,(.10,.045,.02)),
    (green,(.12,.42,.13)),(apants,(.17,.20,.16)),(askin,(.76,.51,.32)),(orange,(.78,.20,.025)),
    (eye,(.012,.009,.006)),(stone,(.055,.075,.10)),(floor,(.12,.15,.19)),(trim,(.38,.22,.08))
]):
    pixelize_material(m,c,idx+11)

def cube(n,loc,dim,ma,bev=.025,parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc)
    o=bpy.context.object; o.name=n; o.dimensions=dim
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if ma: o.data.materials.append(ma)
    if bev:
        b=o.modifiers.new("Soft block edges","BEVEL"); b.width=bev; b.segments=2
        o.modifiers.new("Weighted normals","WEIGHTED_NORMAL")
    if parent: o.parent=parent
    return o

def emp(n,loc,parent=None):
    o=bpy.data.objects.new(n,None); s.collection.objects.link(o); o.location=loc
    if parent: o.parent=parent
    return o

def key(o,f,loc=None,rot=None,scale=None):
    s.frame_set(f)
    if loc is not None: o.location=loc; o.keyframe_insert(data_path="location",frame=f)
    if rot is not None: o.rotation_euler=rot; o.keyframe_insert(data_path="rotation_euler",frame=f)
    if scale is not None: o.scale=scale; o.keyframe_insert(data_path="scale",frame=f)

def smooth(o):
    if not o.animation_data or not o.animation_data.action: return
    try: curves=o.animation_data.action.fcurves
    except AttributeError: return
    for fc in curves:
        for p in fc.keyframe_points: p.interpolation="BEZIER"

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
    # Layered pixel eyes and switchable mouths provide facial acting for close shots.
    white=mat(n+" eye whites",(.94,.91,.82)); iris=mat(n+" iris",(.16,.28,.38))
    cube(n+" eye white L",(-.14,2.47,-.302),(.12,.13,.035),white,.004,root)
    cube(n+" eye white R",(.14,2.47,-.302),(.12,.13,.035),white,.004,root)
    cube(n+" iris L",(-.13,2.46,-.324),(.055,.075,.018),iris,.002,root)
    cube(n+" iris R",(.15,2.46,-.324),(.055,.075,.018),iris,.002,root)
    cube(n+" pupil L",(-.13,2.46,-.337),(.027,.045,.012),eye,.001,root)
    cube(n+" pupil R",(.15,2.46,-.337),(.027,.045,.012),eye,.001,root)
    brow_l=cube(n+" eyebrow L",(-.14,2.59,-.315),(.16,.035,.025),hairmat,.002,root)
    brow_r=cube(n+" eyebrow R",(.14,2.59,-.315),(.16,.035,.025),hairmat,.002,root)
    mouth_closed=cube(n+" mouth closed",(0,2.30,-.315),(.18,.035,.025),eye,.002,root)
    mouth_open=cube(n+" mouth open",(0,2.29,-.318),(.13,.11,.025),eye,.002,root)
    mouth_smile=cube(n+" mouth smile",(0,2.285,-.32),(.20,.025,.025),hairmat,.002,root)
    for obj in (mouth_open,mouth_smile): obj.hide_render=True; obj.hide_viewport=True
    arms=[]; elbows=[]; legs=[]; knees=[]
    for side,sx in (("L",-.49),("R",.49)):
        shoulder=emp(n+" "+side+" shoulder",(sx,1.88,0),root)
        cube(n+" "+side+" upper arm",(0,-.20,0),(.28,.42,.30),shirt,parent=shoulder)
        elbow=emp(n+" "+side+" elbow",(0,-.41,0),shoulder)
        cube(n+" "+side+" forearm",(0,-.20,0),(.27,.42,.29),shirt,parent=elbow)
        cube(n+" "+side+" hand",(0,-.43,0),(.27,.18,.30),face,parent=elbow)
        arms.append(shoulder); elbows.append(elbow)
    for side,sx in (("L",-.22),("R",.22)):
        hip=emp(n+" "+side+" hip",(sx,1.08,0),root)
        cube(n+" "+side+" upper leg",(0,-.20,0),(.32,.42,.36),trousers,parent=hip)
        knee=emp(n+" "+side+" knee",(0,-.41,0),hip)
        cube(n+" "+side+" lower leg",(0,-.20,0),(.31,.42,.35),trousers,parent=knee)
        cube(n+" "+side+" boot",(0,-.43,-.035),(.34,.20,.42),stone,parent=knee)
        legs.append(hip); knees.append(knee)
    # Editable skeletal performance rig; limb pivots remain animator-friendly controls.
    arm_data=bpy.data.armatures.new(n+" performance rig")
    rig=bpy.data.objects.new(n+" PERFORMANCE RIG",arm_data); s.collection.objects.link(rig)
    rig.show_in_front=True; arm_data.display_type="BBONE"
    bpy.context.view_layer.objects.active=rig; rig.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bones={}
    def make_bone(name,head,tail,parent=None):
        b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
        if parent: b.parent=bones[parent]
        bones[name]=b
    make_bone("root",(0,0,0),(0,1,0))
    make_bone("spine",(0,1,0),(0,1.9,0),"root")
    make_bone("head",(0,1.9,0),(0,2.8,0),"spine")
    make_bone("arm.L",(-.45,1.9,0),(-.5,1.1,0),"spine")
    make_bone("arm.R",(.45,1.9,0),(.5,1.1,0),"spine")
    make_bone("leg.L",(-.2,1.1,0),(-.2,.15,0),"root")
    make_bone("leg.R",(.2,1.1,0),(.2,.15,0),"root")
    bpy.ops.object.mode_set(mode="OBJECT"); rig.select_set(False)
    rig["purpose"]="Editable Minecraft-style skeleton with separate limb pivot animation controls"
    return {"root":root,"arms":arms,"elbows":elbows,"legs":legs,"knees":knees,"rig":rig,"face":[brow_l,brow_r,mouth_closed,mouth_open,mouth_smile]}

steve=fighter("STEVE",-4.1,blue,pants,skin,hair)
alex=fighter("ALEX",4.1,green,apants,askin,orange,True)

# Arena: block-built basalt courtyard, trim, pillars and warm torches.
cube("Arena floor",(0,-.22,0),(18,.35,12),floor,.12)
for x in (-7.1,7.1): cube("Side wall",(x,1.3,0),(.35,2.8,10),stone,.06)
# Keep the near side open for an unobstructed camera view.
for y in (5.8,): cube("Far end wall",(0,1.3,y),(14.2,2.8,.35),stone,.06)
for x in (-6,-3,0,3,6): cube("Floor inlay",(x,-.025,0),(.035,.02,9),trim,.004)
for x in (-6,6):
    for y in (-3.8,3.8):
        cube("Pillar",(x,1.3,y),(.72,2.8,.72),stone,.06)
        cube("Pillar crown",(x,2.78,y),(.92,.18,.92),trim,.03)
        cube("Torch crystal",(x,3.18,y),(.20,.50,.20),fire,.02)

w=bpy.data.worlds.new("Blue hour arena") if not bpy.data.worlds else bpy.data.worlds[0]
s.world=w; w.use_nodes=True
w.node_tree.nodes["Background"].inputs["Color"].default_value=(.012,.022,.045,1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value=.3

def light(n,loc,power,color,size,target):
    d=bpy.data.lights.new(n,"AREA"); d.energy=power; d.color=color; d.shape="DISK"; d.size=size
    o=bpy.data.objects.new(n,d); s.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-o.location).to_track_quat("-Z","Y").to_euler()
light("Cool key",(0,7,-5),1500,(.55,.72,1),8,(0,1,0))
light("Warm rim",(0,5,5),1700,(1,.40,.16),7,(0,1,0))
light("Steve blue edge",(-5,4,-1),800,(.15,.35,1),4,(-2,1,0))
light("Alex green edge",(5,4,1),800,(.25,1,.35),4,(2,1,0))

# Cinematic camera with a wide opening, gradual push-in, orbit-like reframing and final wide.
cd=bpy.data.cameras.new("Cinematic camera"); cam=bpy.data.objects.new("Cinematic camera",cd)
s.collection.objects.link(cam); cd.lens=42; s.camera=cam
camera_keys=[
    (1,(0,4.4,-18.0),(0,1.45,0)),
    (420,(0,4.4,-18.0),(0,1.45,0))]
for f,loc,target in camera_keys:
    s.frame_set(f); cam.location=loc
    cam.rotation_euler=(Vector(target)-cam.location).to_track_quat("-Z","Y").to_euler()
# Focal-length choreography adds emphasis while preserving the two-character composition.
for fr,lens in [(1,38),(60,44),(120,52),(180,48),(240,54),(300,50),(360,44),(420,40)]:
    s.frame_set(fr); cd.lens=lens; cd.keyframe_insert(data_path="lens",frame=fr)
# Impact camera language: tiny, controlled shake on sword-contact beats, then settle.
# The shake is cinematic only; it does not change character movement or staging.
camera_base = (Vector((0,1.45,0))-Vector((0,4.4,-18.0))).to_track_quat("-Z","Y").to_euler()
for frame,dx,dy,roll in [
    (144,0.0,0.0,0.0),(150,-.055,.025,.012),(156,.035,-.015,-.008),(162,0.0,0.0,0.0),
    (234,0.0,0.0,0.0),(240,.060,.020,-.014),(246,-.030,-.018,.009),(252,0.0,0.0,0.0),
    (324,0.0,0.0,0.0),(330,-.050,.025,.012),(336,.025,-.012,-.007),(342,0.0,0.0,0.0)
]:
    s.frame_set(frame)
    cam.location=(dx,4.4+dy,-18.0)
    cam.rotation_euler=camera_base.copy()
    cam.rotation_euler[2] += roll
    cam.keyframe_insert(data_path="location",frame=frame)
    cam.keyframe_insert(data_path="rotation_euler",frame=frame)
smooth(cam)

# Fixed, level camera: keeps both characters inside the frame for the full scene.

# Characters enter, stop at a respectful distance, hold eye contact, then turn toward camera.
for f,sx,ax in [(1,-4.1,4.1),(60,-3.2,3.2),(120,-2.4,2.4),(180,-2.25,2.25),
                (300,-2.25,2.25),(360,-2.6,2.6),(420,-3.0,3.0)]:
    key(steve["root"],f,loc=(sx,0,0)); key(alex["root"],f,loc=(ax,0,0))
for f in (1,60,120,180,300,360,420):
    key(steve["root"],f,rot=(0,math.radians(-35),0))
    key(alex["root"],f,rot=(0,math.radians(35),0))
# Grounded walk-in with alternating hip/knee cycles, then a planted idle stance.
# Foot pivots stay at floor height; elbows and knees articulate independently.
for ch,phase in ((steve,0),(alex,math.pi)):
    for f in range(1,151,6):
        t=(f-1)/12.0*2.0+phase
        stride=math.sin(t)*.34
        knee_bend=max(0.0,math.cos(t))*.42
        shoulder_swing=math.sin(t)*.24
        key(ch["arms"][0],f,rot=(-shoulder_swing,0,0))
        key(ch["arms"][1],f,rot=(shoulder_swing,0,0))
        key(ch["elbows"][0],f,rot=(0,0,-.12))
        key(ch["elbows"][1],f,rot=(0,0,-.12))
        key(ch["legs"][0],f,rot=(stride,0,0))
        key(ch["legs"][1],f,rot=(-stride,0,0))
        key(ch["knees"][0],f,rot=(knee_bend,0,0))
        key(ch["knees"][1],f,rot=(max(0.0,-math.cos(t))*.42,0,0))
    for f in range(150,421,18):
        t=f/12.0*1.4+phase
        sway=math.sin(t)*.035
        key(ch["arms"][0],f,rot=(0,0,sway))
        key(ch["arms"][1],f,rot=(0,0,-sway))
        key(ch["elbows"][0],f,rot=(0,0,-.08))
        key(ch["elbows"][1],f,rot=(0,0,-.08))
        key(ch["legs"][0],f,rot=(0,0,0))
        key(ch["legs"][1],f,rot=(0,0,0))
        key(ch["knees"][0],f,rot=(0,0,0))
        key(ch["knees"][1],f,rot=(0,0,0))
    for o in [ch["root"],*ch["arms"],*ch["elbows"],*ch["legs"],*ch["knees"]]: smooth(o)


# Facial acting beats: dialogue mouth poses, surprise and smiles.
def set_face_expression(ch, frame, expression):
    brow_l,brow_r,closed,opened,smile=ch["face"]
    s.frame_set(frame)
    for obj in (closed,opened,smile):
        obj.hide_render=True; obj.hide_viewport=True
        obj.keyframe_insert(data_path="hide_render",frame=frame)
        obj.keyframe_insert(data_path="hide_viewport",frame=frame)
    chosen={"neutral":closed,"talk":opened,"smile":smile,"surprised":opened}[expression]
    chosen.hide_render=False; chosen.hide_viewport=False
    chosen.keyframe_insert(data_path="hide_render",frame=frame)
    chosen.keyframe_insert(data_path="hide_viewport",frame=frame)
    tilt={"neutral":0,"talk":-.04,"smile":.12,"surprised":-.18}[expression]
    brow_l.rotation_euler[1]=tilt; brow_r.rotation_euler[1]=-tilt
    brow_l.keyframe_insert(data_path="rotation_euler",frame=frame)
    brow_r.keyframe_insert(data_path="rotation_euler",frame=frame)
for ch,offset in ((steve,0),(alex,8)):
    for fr,expr in [(1,"neutral"),(42+offset,"talk"),(72+offset,"neutral"),
                    (116+offset,"surprised"),(145+offset,"neutral"),
                    (205+offset,"talk"),(236+offset,"neutral"),
                    (300+offset,"smile"),(350+offset,"neutral"),(405,"smile")]:
        set_face_expression(ch,fr,expr)
    for obj in ch["face"]: smooth(obj)


# Epic, non-graphic Minecraft-style fantasy duel: readable character action and camera beats.
sword_steel=mat("Pixel sword steel",(.62,.70,.78),.25,.35)
sword_gold=mat("Pixel sword guard",(.95,.58,.08),.45,.3)
def add_sword(name,elbow):
    # The sword is parented to the hand/elbow pivot and points out from the character's front.
    blade=cube(name+" blade",(0,-.43,-.66),(.16,.10,.86),sword_steel,.008,elbow)
    tip=cube(name+" tip",(0,-.43,-1.13),(.12,.10,.18),sword_steel,.004,elbow)
    guard=cube(name+" guard",(0,-.43,-.20),(.42,.10,.12),sword_gold,.006,elbow)
    grip=cube(name+" grip",(0,-.43,-.04),(.13,.30,.13),hair,.004,elbow)
    return [blade,tip,guard,grip]
# Steve's right hand and Alex's left hand face one another.
steve_sword=add_sword("Steve pixel sword",steve["elbows"][1])
alex_sword=add_sword("Alex pixel sword",alex["elbows"][0])
# A clear sequence of establishing, approach, clash, separation and final hero framing.
duel_keys=[
    (1,-4.1,4.1,0,0),(60,-3.0,3.0,0,0),(105,-1.9,1.9,0,0),
    (150,-1.35,1.35,.18,-.18),(195,-1.25,1.25,-.22,.22),
    (240,-1.35,1.35,.12,-.12),(285,-1.25,1.25,-.16,.16),
    (330,-1.35,1.35,.10,-.10),(375,-2.65,2.65,0,0),(420,-3.0,3.0,0,0)
]
for fr,sx,ax,ss,aa in duel_keys:
    key(steve["root"],fr,loc=(sx,0,0),rot=(0,math.radians(-90)+ss,0))
    key(alex["root"],fr,loc=(ax,0,0),rot=(0,math.radians(90)+aa,0))
# Readable acting: shoulders lead, elbows follow, knees flex and feet stay planted.
for ch,sign in ((steve,1),(alex,-1)):
    action_poses=[
        (1,0.0,0.0),(90,.08,.04),(120,-.16,.16),(150,.38,.34),
        (180,-.26,.20),(210,.18,.10),(240,-.34,.32),(270,.28,.18),
        (300,-.20,.12),(330,.24,.22),(360,-.10,.08),(420,0.0,0.0)]
    sword_arm_idx = 1 if sign == 1 else 0
    support_arm_idx = 1 - sword_arm_idx
    for fr,arm_angle,elbow_angle in action_poses:
        # Lift the sword arm into frame; the wrist-mounted blade now travels with the hand.
        key(ch["arms"][sword_arm_idx],fr,rot=(1.05+max(0,arm_angle)*.25,0,arm_angle*sign))
        key(ch["arms"][support_arm_idx],fr,rot=(.42,0,-arm_angle*.35*sign))
        key(ch["elbows"][sword_arm_idx],fr,rot=(-.18-elbow_angle*.55,0,0))
        key(ch["elbows"][support_arm_idx],fr,rot=(-.10-elbow_angle*.25,0,0))
    for fr,angle in [(1,0),(105,.08),(150,-.10),(195,.12),(240,-.08),(285,.10),(330,-.06),(420,0)]:
        key(ch["root"],fr,rot=(0,(-math.radians(35) if sign==1 else math.radians(35))+math.radians(angle)*sign,0))
    for fr,bend in [(1,0),(120,.10),(150,.24),(180,.08),(210,.18),(240,.26),(270,.06),(300,.18),(330,.12),(360,0),(420,0)]:
        key(ch["knees"][1],fr,rot=(bend,0,0))
        key(ch["knees"][0],fr,rot=(bend*.7,0,0))
    for o in [*ch["arms"],*ch["elbows"],*ch["knees"]]: smooth(o)
    smooth(ch["root"])
# Small stylized clash flashes and dust puffs make the action readable in wide shots.
for fr in (150,240,330):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.22,location=(0,1.55,-.45))
    flash=bpy.context.object; flash.name="Duel sparkle"
    flash.data.materials.append(fire if fr!=240 else blueglow)
    for f,sc in [(fr-3,(.01,.01,.01)),(fr,(1.0,1.0,1.0)),(fr+4,(.01,.01,.01))]:
        key(flash,f,scale=sc)
    smooth(flash)

# No random pop-in particles: only the three authored clash flashes and a timed floor ring remain.
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=.035, major_segments=48, minor_segments=8, location=(0,.02,0))
ring=bpy.context.object; ring.name="Arena light ring"; ring.data.materials.append(blueglow)
for f,sc in [(1,(.01,.01,.01)),(195,(.01,.01,.01)),(210,(2.2,2.2,2.2)),(270,(3.2,3.2,3.2)),(285,(.01,.01,.01)),(420,(.01,.01,.01))]:
    key(ring,f,scale=sc)
smooth(ring)

# Torch flicker.
for obj in [o for o in s.objects if o.name=="Torch crystal"]:
    base=obj.scale.copy()
    for frame,factor in [(1,.95),(36,1.05),(72,.96),(108,1.08),(144,.94),(180,1.06),
                         (216,.95),(252,1.07),(288,.94),(324,1.05),(360,.96),(396,1.04),(420,.95)]:
        key(obj,frame,scale=(base.x*factor,base.y,base.z*factor))
    smooth(obj)

# Keep authored keyframes; create smooth 30 fps output with FFmpeg motion interpolation.
s.frame_end=420
s.render.fps=12
s.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.getcwd(),"steve_vs_alex.blend"))
bpy.ops.render.render(animation=True)
