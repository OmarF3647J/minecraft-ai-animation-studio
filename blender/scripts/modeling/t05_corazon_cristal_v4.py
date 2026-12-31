"""
PRP_002 V4 — Corazón de cristal, silueta refinada y volumen variable.
Blender 4.5 LTS.

Ejecutar desde la raíz:
blender --background --factory-startup --python-exit-code 1 \
  --python blender/scripts/modeling/t05_corazon_cristal_v4.py

Genera archivos V4 independientes. No modifica V1, V2 ni V3.
Conserva SOCKET_CRYSTAL y el eje frontal -Y.
"""

import bpy
import os
import json
import math
from datetime import datetime, timezone
from mathutils import Vector

ASSET_ID = "PRP_002_CORAZON_CRISTAL"
VERSION = "V4"
PREFIX = ASSET_ID + "_" + VERSION
ASSET_COLLECTION = "COL_" + PREFIX + "_ASSET"
STAGE_COLLECTION = "COL_" + PREFIX + "_STAGE"
ROOT_NAME = PREFIX + "_ROOT"
SOCKET_NAME = "SOCKET_CRYSTAL"
CELL = 0.065
FRONT_AXIS = "-Y"

# 17 columnas x 15 filas. La hendidura superior y la punta inferior
# quedan definidas por la silueta, no por una aproximación elipsoidal.
HEART_MASK = (
    "00111100000111100",
    "01111110001111110",
    "11111111011111111",
    "11111111111111111",
    "11111111111111111",
    "11111111111111111",
    "01111111111111110",
    "00111111111111100",
    "00011111111111000",
    "00001111111110000",
    "00000111111100000",
    "00000011111000000",
    "00000001110000000",
    "00000000100000000",
    "00000000100000000",
)
ROWS = len(HEART_MASK)
COLS = len(HEART_MASK[0])
EXPECTED_VOXELS = sum(row.count("1") for row in HEART_MASK)
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(SCRIPT_DIR, "../../../"))
ASSETS_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "assets")
BLEND_OUT = os.path.join(ASSETS_DIR, "models", "props", PREFIX + ".blend")
GLB_OUT = os.path.join(ASSETS_DIR, "exports", "glb", PREFIX + ".glb")
RENDER_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "renders", "modelos")
REPORT_DIR = os.path.join(PROJECT_ROOT, "projects", "historia", "reports")
JSON_REPORT = os.path.join(REPORT_DIR, "validacion_" + PREFIX.lower() + ".json")
MD_REPORT = os.path.join(REPORT_DIR, "informe_" + PREFIX.lower() + ".md")


def ensure_dirs():
    for path in (os.path.dirname(BLEND_OUT), os.path.dirname(GLB_OUT),
                 RENDER_DIR, REPORT_DIR):
        os.makedirs(path, exist_ok=True)


def new_collection(name):
    old = bpy.data.collections.get(name)
    if old:
        for obj in list(old.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(old)
    col = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(col)
    return col


def make_mat(name, color, metallic=0.0, roughness=0.28,
             emission=0.0, transmission=0.0):
    old = bpy.data.materials.get(name)
    if old:
        bpy.data.materials.remove(old, do_unlink=True)
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1.0)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    if bsdf is None:
        bsdf = mat.node_tree.nodes.new("ShaderNodeBsdfPrincipled")
        out = mat.node_tree.nodes.get("Material Output") or mat.node_tree.nodes.new("ShaderNodeOutputMaterial")
        mat.node_tree.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = roughness
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = 1.48
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    elif "Transmission" in bsdf.inputs:
        bsdf.inputs["Transmission"].default_value = transmission
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*color, 1.0)
    elif "Emission" in bsdf.inputs:
        bsdf.inputs["Emission"].default_value = (*color, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = emission
    return mat


def depth_at_x(x):
    # Centro grueso y bordes afinados. Evita que el corazón parezca una placa.
    nx = min(0.98, abs(x) / (WIDTH * 0.53))
    return 0.32 + 0.27 * math.sqrt(max(0.0, 1.0 - nx * nx))


def front_y(x):
    return -depth_at_x(x) * 0.5


def build_heart_body(collection, root, materials):
    vertices, faces, face_mats = [], [], []
    occupied = set()
    for row, line in enumerate(HEART_MASK):
        for col, bit in enumerate(line):
            if bit == "1":
                occupied.add((row, col))

    # Cada celda es un prisma con profundidad variable según su posición.
    # Se combinan en una sola malla para mantener una jerarquía simple.
    for row, col in sorted(occupied):
        x0 = (col - COLS * 0.5) * CELL
        x1 = x0 + CELL
        z1 = (ROWS * 0.5 - row) * CELL
        z0 = z1 - CELL
        xc = (x0 + x1) * 0.5
        d = depth_at_x(xc)
        yf, yb = -d * 0.5, d * 0.5
        base = len(vertices)
        vertices.extend((
            (x0,yf,z0),(x1,yf,z0),(x1,yf,z1),(x0,yf,z1),
            (x0,yb,z0),(x1,yb,z0),(x1,yb,z1),(x0,yb,z1),
        ))
        local_faces = (
            (0,1,2,3), (5,4,7,6),
            (4,0,3,7), (1,5,6,2),
            (3,2,6,7), (4,5,1,0),
        )
        front_tone = 0
        if row <= 2:
            front_tone = 2 if (col + row) % 3 == 0 else 1
        elif (row + col * 2) % 11 == 0:
            front_tone = 2
        elif (row * 3 + col) % 13 == 0:
            front_tone = 3
        choices = (front_tone, 0, 1, 2, 2, 1)
        for index, face in enumerate(local_faces):
            faces.append(tuple(base + v for v in face))
            face_mats.append(choices[index])

    mesh = bpy.data.meshes.new(PREFIX + "_HEART_SILHOUETTE_MESH")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    for mat in materials:
        mesh.materials.append(mat)
    for poly, material_index in zip(mesh.polygons, face_mats):
        poly.material_index = material_index
    body = bpy.data.objects.new(PREFIX + "_HEART_BODY", mesh)
    collection.objects.link(body)
    body.parent = root
    body["role"] = "voxel_heart_with_variable_depth"
    body["voxel_count"] = len(occupied)
    body["front_silhouette"] = "17x15_heart_mask"
    body["depth_profile"] = "center_thick_edges_tapered"

    bevel = body.modifiers.new("CRISP_MICRO_BEVEL", "BEVEL")
    bevel.width = 0.0022
    bevel.segments = 2
    bevel.limit_method = "ANGLE"
    bevel.angle_limit = math.radians(28)
    body.modifiers.new("WEIGHTED_NORMALS", "WEIGHTED_NORMAL")
    return body, len(occupied)


def create_crystal(collection, root, name, location, direction, height,
                   radius, materials, sides=6):
    direction = Vector(direction).normalized()
    verts = []
    rings = ((0.0, radius * 0.74),
             (0.15, radius),
             (0.78, radius * 0.55))
    for z_fraction, ring_radius in rings:
        for i in range(sides):
            angle = math.radians(15) + 2 * math.pi * i / sides
            verts.append((math.cos(angle)*ring_radius,
                          math.sin(angle)*ring_radius,
                          height*z_fraction))
    tip = len(verts)
    verts.append((radius*0.04, -radius*0.025, height))
    faces = [tuple(reversed(range(sides)))]
    indices = [2]
    for layer in range(2):
        a, b = layer*sides, (layer+1)*sides
        for i in range(sides):
            j = (i+1) % sides
            faces.append((a+i,a+j,b+j,b+i))
            indices.append(0 if i % 3 else 1)
    upper = 2*sides
    for i in range(sides):
        j = (i+1) % sides
        faces.append((upper+i,upper+j,tip))
        indices.append(1 if i % 2 else 0)

    mesh = bpy.data.meshes.new(name + "_MESH")
    mesh.from_pydata(verts, [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for polygon, index in zip(mesh.polygons, indices):
        polygon.material_index = index
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = direction.to_track_quat("Z","Y").to_euler()
    obj.parent = root
    obj["role"] = "embedded_amethyst_cluster"
    obj["base_embedded"] = True
    return obj


def create_core(collection, root, materials):
    # Núcleo más oscuro y facetado para que conserve color y detalle.
    radius = 0.105
    y_front, y_ring, y_back = -0.105, -0.018, 0.072
    verts = [(0.0,y_front,0.0)]
    for i in range(8):
        angle = math.radians(22.5 + 45*i)
        verts.append((math.cos(angle)*radius,y_ring,
                      math.sin(angle)*radius))
    back = len(verts)
    verts.append((0.0,y_back,0.0))
    faces, indices = [], []
    for i in range(8):
        j = (i+1) % 8
        faces.append((0,i+1,j+1))
        indices.append(0 if i%2 else 1)
        faces.append((back,j+1,i+1))
        indices.append(2)
    mesh = bpy.data.meshes.new(PREFIX + "_CORE_MESH")
    mesh.from_pydata(verts, [], faces)
    for mat in materials:
        mesh.materials.append(mat)
    for poly,index in zip(mesh.polygons,indices):
        poly.material_index = index
    mesh.update()
    obj = bpy.data.objects.new(PREFIX + "_INSET_CORE",mesh)
    collection.objects.link(obj)
    obj.location = (0.0,front_y(0.0)-0.012,0.015)
    obj.parent = root
    obj["role"] = "recessed_magenta_amethyst_core"
    return obj


def create_curve(collection, root, name, points, mat, radius):
    curve = bpy.data.curves.new(name+"_CURVE","CURVE")
    curve.dimensions = "3D"
    curve.resolution_u = 2
    curve.bevel_depth = radius
    curve.bevel_resolution = 3
    spline = curve.splines.new("POLY")
    spline.points.add(len(points)-1)
    for point,co in zip(spline.points,points):
        point.co = (*co,1.0)
    obj = bpy.data.objects.new(name,curve)
    collection.objects.link(obj)
    obj.data.materials.append(mat)
    obj.parent = root
    obj["role"] = "subtle_energy_fracture"
    return obj


def create_particle(collection, root, name, location, radius, mat):
    t = (1+math.sqrt(5))/2
    coords = [(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),
              (0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),
              (t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    coords = [tuple(Vector(v).normalized()*radius) for v in coords]
    triangles = [
        (0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),
        (1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),
        (3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),
        (4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)
    ]
    mesh = bpy.data.meshes.new(name+"_MESH")
    mesh.from_pydata(coords,[],triangles)
    mesh.materials.append(mat)
    mesh.update()
    obj = bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    obj.location = location
    obj.parent = root
    obj["role"] = "floating_crystal_dust"
    return obj


def create_pedestal(collection, name, radius, depth, z, mat):
    n = 8
    verts=[]
    for zz in (z-depth/2,z+depth/2):
        for i in range(n):
            a=2*math.pi*i/n+math.radians(22.5)
            verts.append((math.cos(a)*radius,math.sin(a)*radius,zz))
    faces=[tuple(reversed(range(n))),tuple(range(n,n*2))]
    for i in range(n):
        j=(i+1)%n
        faces.append((i,j,n+j,n+i))
    mesh=bpy.data.meshes.new(name+"_MESH")
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(mat)
    mesh.update()
    obj=bpy.data.objects.new(name,mesh)
    collection.objects.link(obj)
    bevel=obj.modifiers.new("ALTAR_EDGE_BEVEL","BEVEL")
    bevel.width=0.014
    bevel.segments=2
    obj.modifiers.new("ALTAR_NORMALS","WEIGHTED_NORMAL")
    return obj


def aim_at(obj,target):
    obj.rotation_euler=(Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def create_stage(collection):
    scene=bpy.context.scene
    world=bpy.data.worlds.new(PREFIX+"_WORLD")
    world.use_nodes=True
    bg=world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value=(0.003,0.004,0.014,1.0)
    bg.inputs["Strength"].default_value=0.12
    scene.world=world

    def area(name,location,color,energy,size):
        data=bpy.data.lights.new(name,"AREA")
        data.energy=energy
        data.color=color
        data.shape="DISK"
        data.size=size
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj)
        obj.location=location
        aim_at(obj,(0,0,0))
        return obj

    area(PREFIX+"_KEY",(-2.4,-3.0,2.6),(0.54,0.30,1.0),430,2.5)
    area(PREFIX+"_FILL",(2.4,-2.2,0.25),(0.12,0.38,1.0),230,2.3)
    area(PREFIX+"_RIM",(0.4,1.8,2.0),(0.72,0.10,1.0),560,1.9)
    area(PREFIX+"_TOP",(-0.2,0.1,2.8),(0.48,0.35,1.0),230,1.8)

    point_data=bpy.data.lights.new(PREFIX+"_CORE_BOUNCE","POINT")
    point_data.energy=22
    point_data.color=(0.48,0.06,0.95)
    point_data.shadow_soft_size=0.38
    point=bpy.data.objects.new(PREFIX+"_CORE_BOUNCE",point_data)
    collection.objects.link(point)
    point.location=(0,-0.44,0.0)

    # Bruma ligera, con densidad reducida para que no lave los colores.
    volume_mesh=bpy.data.meshes.new(PREFIX+"_VOLUME_MESH")
    s=1.85
    volume_verts=[(-s,-s,-s),(s,-s,-s),(s,s,-s),(-s,s,-s),
                  (-s,-s,s),(s,-s,s),(s,s,s),(-s,s,s)]
    volume_faces=[(0,3,2,1),(4,5,6,7),(0,1,5,4),
                  (1,2,6,5),(2,3,7,6),(3,0,4,7)]
    volume_mesh.from_pydata(volume_verts,[],volume_faces)
    volume_obj=bpy.data.objects.new(PREFIX+"_LIGHT_HAZE",volume_mesh)
    collection.objects.link(volume_obj)
    volume_mat=bpy.data.materials.new(PREFIX+"_MAT_LIGHT_HAZE")
    volume_mat.use_nodes=True
    nodes=volume_mat.node_tree.nodes
    nodes.clear()
    output=nodes.new("ShaderNodeOutputMaterial")
    volume=nodes.new("ShaderNodeVolumePrincipled")
    volume.inputs["Color"].default_value=(0.12,0.07,0.27,1.0)
    volume.inputs["Density"].default_value=0.004
    volume.inputs["Anisotropy"].default_value=0.28
    volume_mat.node_tree.links.new(volume.outputs["Volume"],output.inputs["Volume"])
    volume_mesh.materials.append(volume_mat)

    altar_mat=make_mat(PREFIX+"_MAT_OBSIDIAN",(0.009,0.008,0.025),0.48,0.25)
    altar_edge=make_mat(PREFIX+"_MAT_ALTAR_TRIM",(0.085,0.025,0.18),0.5,0.2,0.12)
    create_pedestal(collection,PREFIX+"_ALTAR_BASE",0.66,0.12,-0.70,altar_mat)
    create_pedestal(collection,PREFIX+"_ALTAR_TOP",0.56,0.045,-0.615,altar_edge)

    ground_mesh=bpy.data.meshes.new(PREFIX+"_GROUND_MESH")
    ground_mesh.from_pydata([(-100,-100,-0.78),(100,-100,-0.78),
                             (100,100,-0.78),(-100,100,-0.78)],[],[(0,1,2,3)])
    ground=bpy.data.objects.new(PREFIX+"_GROUND",ground_mesh)
    collection.objects.link(ground)
    ground.data.materials.append(make_mat(PREFIX+"_MAT_GROUND",(0.006,0.005,0.016),0.2,0.42))

    scene.render.engine="BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples=72
    scene.render.resolution_x=1200
    scene.render.resolution_y=1200
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format="PNG"
    scene.render.image_settings.color_mode="RGBA"
    scene.render.image_settings.color_depth="8"
    scene.render.film_transparent=False
    scene.view_settings.view_transform="AgX"
    scene.view_settings.look="AgX - Medium High Contrast"
    scene.view_settings.exposure=-0.05
    scene.view_settings.gamma=1.0

    scene.use_nodes=True
    tree=scene.node_tree
    tree.nodes.clear()
    layers=tree.nodes.new("CompositorNodeRLayers")
    glare=tree.nodes.new("CompositorNodeGlare")
    glare.glare_type="FOG_GLOW"
    glare.quality="HIGH"
    if hasattr(glare,"threshold"):
        glare.threshold=1.8
    if hasattr(glare,"size"):
        glare.size=7
    glare.mix=-0.82
    composite=tree.nodes.new("CompositorNodeComposite")
    tree.links.new(layers.outputs["Image"],glare.inputs["Image"])
    tree.links.new(glare.outputs["Image"],composite.inputs["Image"])

    cameras={}
    for label,location,scale in (
        ("FRONT",(0,-4.7,0.0),2.45),
        ("SIDE",(4.8,0,0.0),2.45),
        ("THREEQUARTER",(2.65,-4.6,1.95),2.60),
    ):
        name=PREFIX+"_CAM_"+label
        data=bpy.data.cameras.new(name)
        data.type="ORTHO"
        data.ortho_scale=scale
        obj=bpy.data.objects.new(name,data)
        collection.objects.link(obj)
        obj.location=location
        aim_at(obj,(0,0,-0.02))
        cameras[label]=obj
    return cameras,point


def animate(core,point,crystals,particles,core_material):
    scene=bpy.context.scene
    scene.frame_start=1
    scene.frame_end=48
    scene.render.fps=24
    for frame,scale in ((1,1.0),(12,1.028),(24,1.0),(36,1.022),(48,1.0)):
        core.scale=(scale,scale,scale)
        core.keyframe_insert(data_path="scale",frame=frame,group="CORE_PULSE")
    for frame,energy in ((1,18),(12,27),(24,18),(36,25),(48,18)):
        point.data.energy=energy
        point.data.keyframe_insert(data_path="energy",frame=frame,group="CORE_LIGHT")
    for index,obj in enumerate(crystals):
        base=obj.rotation_euler.copy()
        delta=0.008 if index%2 else -0.008
        for frame,offset in ((1,0),(24,delta),(48,0)):
            obj.rotation_euler=(base.x,base.y+offset,base.z)
            obj.keyframe_insert(data_path="rotation_euler",frame=frame,
                                group="CRYSTAL_RESONANCE")
    for index,obj in enumerate(particles):
        z=obj.location.z
        for frame,value in ((1,z-0.018),(24,z+0.024),(48,z-0.018)):
            obj.location.z=value
            obj.keyframe_insert(data_path="location",frame=frame,group="DUST_FLOAT")
    bsdf=core_material.node_tree.nodes.get("Principled BSDF")
    if bsdf and "Emission Strength" in bsdf.inputs:
        socket=bsdf.inputs["Emission Strength"]
        for frame,value in ((1,0.55),(12,0.82),(24,0.55),(36,0.76),(48,0.55)):
            socket.default_value=value
            socket.keyframe_insert(data_path="default_value",frame=frame,
                                   group="CORE_EMISSION")


def validate(root,socket,body,voxel_count,crystals,particles,asset):
    checks=[
        {"test":"root","ok":root is not None},
        {"test":"socket_name","ok":socket.name==SOCKET_NAME},
        {"test":"socket_parent","ok":socket.parent==root},
        {"test":"heart_mask_voxels","ok":voxel_count==EXPECTED_VOXELS,
         "actual":voxel_count,"expected":EXPECTED_VOXELS},
        {"test":"volume_depth","ok":body.dimensions.y>=0.30,
         "actual":round(body.dimensions.y,4)},
        {"test":"crystal_count","ok":len(crystals)>=8,"actual":len(crystals)},
        {"test":"particle_count","ok":len(particles)>=14,"actual":len(particles)},
        {"test":"front_axis","ok":root.get("front_axis")==FRONT_AXIS},
        {"test":"asset_collection","ok":asset.name==ASSET_COLLECTION},
    ]
    return {
        "asset_id":ASSET_ID,"version":VERSION,
        "approval_status":"REQUIRES_VISUAL_REVIEW",
        "blender_version":bpy.app.version_string,
        "front_axis":FRONT_AXIS,"cell_size":CELL,
        "mask_dimensions":[COLS,ROWS],"voxel_count":voxel_count,
        "crystal_count":len(crystals),"particle_count":len(particles),
        "body_dimensions_xyz":[round(v,4) for v in body.dimensions],
        "checks_passed":sum(1 for item in checks if item["ok"]),
        "checks_total":len(checks),"checks":checks,
    }


def export_glb(objects):
    bpy.ops.object.select_all(action="DESELECT")
    export_objects=[obj for obj in objects if obj.type not in {"LIGHT","CAMERA"}]
    for obj in export_objects:
        obj.select_set(True)
    root=next(obj for obj in export_objects if obj.name==ROOT_NAME)
    bpy.context.view_layer.objects.active=root
    bpy.ops.preferences.addon_enable(module="io_scene_gltf2")
    bpy.ops.export_scene.gltf(filepath=GLB_OUT,export_format="GLB",
                              use_selection=True,export_animations=True)
    return os.path.isfile(GLB_OUT)


def write_reports(result,previews,glb_ok):
    result["blend_file"]=BLEND_OUT
    result["glb_file"]=GLB_OUT
    result["glb_exported"]=bool(glb_ok)
    result["preview_files"]=previews
    result["human_visual_approval"]=False
    result["generated_at_utc"]=datetime.now(timezone.utc).isoformat()
    with open(JSON_REPORT,"w",encoding="utf-8") as handle:
        json.dump(result,handle,indent=2,ensure_ascii=False)

    lines=[
        "# PRP_002 Corazón de cristal — V4","",
        "**Estado:** propuesta refinada; requiere revisión visual.","",
        "## Cambios",
        "- Silueta frontal de corazón de 17 x 15 celdas con hendidura superior definida.",
        "- Profundidad variable: cuerpo más grueso en el centro y afinado en los bordes.",
        "- Cristales facetados agrupados e incrustados, sin exceso de púas.",
        "- Núcleo magenta-violeta reducido y con emisión controlada.",
        "- Fracturas energéticas finas y arcos de resonancia discontinuos.",
        "- Bruma volumétrica más ligera para preservar contraste y color.",
        "- Altar de presentación separado del GLB del prop.",
        "- Animación sutil de núcleo, luz, cristales y polvo.",
        "- Socket SOCKET_CRYSTAL y eje -Y conservados.","",
        "## Archivos",f"- BLEND: {BLEND_OUT}",
        f"- GLB: {GLB_OUT} (exportado: {'sí' if glb_ok else 'no'})",
        f"- Validación: {JSON_REPORT}","","## Renders",
    ]
    lines.extend("- "+path for path in previews)
    lines += ["","## Pruebas",
              f"- Aprobadas: {result['checks_passed']}/{result['checks_total']}"]
    lines.extend("- [{}] {}".format("OK" if item["ok"] else "ERROR",item)
                 for item in result["checks"])
    lines += ["","V1, V2 y V3 permanecen intactas.",
              "La validación técnica no sustituye la aprobación artística.",""]
    with open(MD_REPORT,"w",encoding="utf-8") as handle:
        handle.write("\n".join(lines))


def generate():
    if bpy.app.version<(4,5,0):
        raise RuntimeError("Se requiere Blender 4.5 LTS o superior.")
    allowed={"Cube","Camera","Light"}
    unexpected=[obj.name for obj in bpy.context.scene.objects if obj.name not in allowed]
    if unexpected:
        raise RuntimeError("Escena no limpia; usa --factory-startup. "+", ".join(unexpected))

    ensure_dirs()
    for obj in list(bpy.context.scene.objects):
        bpy.data.objects.remove(obj,do_unlink=True)

    asset=new_collection(ASSET_COLLECTION)
    stage=new_collection(STAGE_COLLECTION)
    root=bpy.data.objects.new(ROOT_NAME,None)
    root.empty_display_type="SPHERE"
    root.empty_display_size=0.10
    root["asset_id"]=ASSET_ID
    root["version"]=VERSION
    root["front_axis"]=FRONT_AXIS
    root["approval_status"]="REQUIRES_VISUAL_REVIEW"
    asset.objects.link(root)

    body_mats=[
        make_mat(PREFIX+"_MAT_DEEP_AMETHYST",(0.075,0.012,0.22),0.25,0.25,0.02),
        make_mat(PREFIX+"_MAT_PURPLE",(0.16,0.025,0.40),0.22,0.24,0.05),
        make_mat(PREFIX+"_MAT_LAVENDER",(0.28,0.085,0.52),0.18,0.21,0.10),
        make_mat(PREFIX+"_MAT_EDGE",(0.42,0.23,0.70),0.18,0.19,0.16),
    ]
    crystal_mats=[
        make_mat(PREFIX+"_MAT_CRYSTAL",(0.16,0.025,0.47),0.18,0.16,0.10,0.08),
        make_mat(PREFIX+"_MAT_CRYSTAL_LIGHT",(0.34,0.16,0.72),0.10,0.15,0.20,0.05),
        make_mat(PREFIX+"_MAT_CRYSTAL_DARK",(0.035,0.006,0.14),0.25,0.23,0.02),
    ]
    core_mats=[
        make_mat(PREFIX+"_MAT_CORE_MAGENTA",(0.34,0.025,0.58),0.10,0.13,0.55,0.03),
        make_mat(PREFIX+"_MAT_CORE_LILAC",(0.46,0.15,0.72),0.08,0.12,0.42,0.02),
        make_mat(PREFIX+"_MAT_CORE_DEEP",(0.075,0.018,0.28),0.16,0.16,0.20,0.02),
    ]
    vein_mat=make_mat(PREFIX+"_MAT_ENERGY_VEIN",(0.34,0.12,0.78),0.05,0.18,0.85)
    dust_mat=make_mat(PREFIX+"_MAT_DUST",(0.20,0.55,0.92),0.0,0.18,1.15)
    arc_mat=make_mat(PREFIX+"_MAT_ARC",(0.22,0.34,0.88),0.14,0.18,0.62)

    body,voxel_count=build_heart_body(asset,root,body_mats)
    socket=bpy.data.objects.new(SOCKET_NAME,None)
    socket.empty_display_type="ARROWS"
    socket.empty_display_size=0.15
    socket.location=(0,0,0)
    socket["purpose"]="Punto de montaje del Corazón de cristal"
    socket["front_axis"]=FRONT_AXIS
    asset.objects.link(socket)
    socket.parent=root

    crystals=[]
    # Menos puntas, más grandes en la base y claramente nacidas del cuerpo.
    crystal_specs=(
        ("TOP_LEFT",-0.285,0.285,0.25,0.066,(-0.18,-0.78,0.60)),
        ("TOP_RIGHT",0.285,0.285,0.27,0.068,(0.18,-0.78,0.60)),
        ("LEFT_SHOULDER",-0.475,0.005,0.205,0.060,(-0.62,-0.62,0.28)),
        ("RIGHT_SHOULDER",0.475,0.005,0.215,0.062,(0.62,-0.62,0.28)),
        ("LOW_LEFT",-0.235,-0.335,0.17,0.050,(-0.32,-0.68,-0.48)),
        ("LOW_RIGHT",0.235,-0.335,0.18,0.052,(0.32,-0.68,-0.48)),
        ("REAR_CROWN",0.0,0.37,0.20,0.052,(0.0,0.75,0.68)),
        ("BOTTOM_TIP",0.0,-0.48,0.15,0.045,(0.0,-0.52,-0.85)),
    )
    for label,x,z,height,radius,direction in crystal_specs:
        location=(x,front_y(x)+0.045,z)
        crystals.append(create_crystal(
            asset,root,PREFIX+"_CRYSTAL_"+label,location,direction,
            height,radius,crystal_mats
        ))

    core=create_core(asset,root,core_mats)

    # Las grietas se apoyan en el frente del volumen; no forman un aro blanco.
    fracture_paths=(
        ((-0.11,0.13),(-0.17,0.20),(-0.24,0.25),(-0.30,0.32)),
        ((0.11,0.13),(0.17,0.20),(0.24,0.25),(0.30,0.32)),
        ((-0.12,-0.10),(-0.18,-0.16),(-0.23,-0.24),(-0.26,-0.32)),
        ((0.12,-0.10),(0.18,-0.16),(0.23,-0.24),(0.26,-0.32)),
        ((-0.02,0.16),(-0.04,0.23),(-0.03,0.29)),
        ((0.03,-0.15),(0.04,-0.22),(0.02,-0.31)),
    )
    for index,path in enumerate(fracture_paths,1):
        points=[(x,front_y(x)-0.009,z) for x,z in path]
        create_curve(asset,root,PREFIX+"_FRACTURE_{:02d}".format(index),
                     points,vein_mat,0.0023)

    # Arcos cortos, discretos, para sugerir energía contenida.
    for index,(start,end) in enumerate(((-58,-18),(18,58),(125,158),(202,235)),1):
        points=[]
        for step in range(9):
            angle=math.radians(start+(end-start)*step/8)
            x=math.cos(angle)*0.155
            z=0.015+math.sin(angle)*0.155
            points.append((x,front_y(x)-0.017,z))
        create_curve(asset,root,PREFIX+"_RESONANCE_ARC_{:02d}".format(index),
                     points,arc_mat,0.0030)

    particle_data=(
        (-0.66,-0.14,0.42,0.010),(0.66,-0.12,0.40,0.011),
        (-0.72,0.04,0.02,0.008),(0.72,0.02,-0.17,0.009),
        (-0.45,-0.29,0.61,0.009),(0.48,-0.26,0.65,0.010),
        (-0.34,-0.40,-0.54,0.009),(0.35,-0.38,-0.56,0.009),
        (-0.58,0.13,0.24,0.008),(0.60,0.14,0.20,0.008),
        (-0.16,-0.47,0.70,0.007),(0.18,-0.44,0.68,0.008),
        (-0.77,-0.03,0.16,0.008),(0.78,-0.02,0.04,0.008),
        (-0.50,0.14,-0.39,0.009),(0.52,0.15,-0.41,0.009),
    )
    particles=[]
    for index,(x,y,z,radius) in enumerate(particle_data,1):
        particles.append(create_particle(
            asset,root,PREFIX+"_DUST_{:02d}".format(index),
            (x,y,z),radius,dust_mat
        ))

    cameras,point=create_stage(stage)
    animate(core,point,crystals,particles,core_mats[0])

    scene=bpy.context.scene
    previews=[]
    for label,filename in (
        ("FRONT","PRP_002_V4_front.png"),
        ("SIDE","PRP_002_V4_side.png"),
        ("THREEQUARTER","PRP_002_V4_threequarter.png"),
    ):
        scene.camera=cameras[label]
        scene.render.filepath=os.path.join(RENDER_DIR,filename)
        bpy.ops.render.render(write_still=True)
        previews.append(scene.render.filepath)

    result=validate(root,socket,body,voxel_count,crystals,particles,asset)
    if not all(item["ok"] for item in result["checks"]):
        write_reports(result,previews,False)
        raise RuntimeError("Falló la validación; consulta el informe JSON.")

    glb_ok=False
    try:
        glb_ok=export_glb(list(asset.objects))
    except Exception as exc:
        result["glb_export_error"]=str(exc)

    scene.camera=cameras["THREEQUARTER"]
    scene.render.filepath=os.path.join(RENDER_DIR,"PRP_002_V4_threequarter.png")
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
    write_reports(result,previews,glb_ok)

    print("PRP_002 V4 GENERADO")
    print("VOXELES:",voxel_count)
    print("CRISTALES:",len(crystals))
    print("PARTICULAS:",len(particles))
    print("BLEND:",BLEND_OUT)
    print("GLB:",GLB_OUT if glb_ok else "NO EXPORTADO")
    print("RENDERS:",previews)
    print("VALIDACION:",result["checks_passed"],"/",result["checks_total"])
    print("V1, V2 Y V3 PERMANECEN INTACTAS.")


if __name__=="__main__":
    generate()
