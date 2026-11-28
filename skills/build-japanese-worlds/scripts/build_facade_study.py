#!/usr/bin/env python3
"""Authored construction specimen; no location, scan, code, or realism certification.

Run with Blender --background --python-exit-code 1 --python THIS --
--mode candidate --output NEW.blend --report NEW.json [--render-dir NEW_DIR].
Import build_assembly(config) for scoped in-memory updates in a candidate process.
All dimensions use meters. Front is -Y, vertical is +Z. See assembly-study.md.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
import uuid

import bpy
import bmesh
from mathutils import Vector

VERSION = "1.0.0"
OWNER = "build-japanese-worlds.facade-study"
DEFAULTS = Path(__file__).resolve().parents[1] / "assets" / "facade-study.json"
ROLES = ("core", "cladding", "plinth", "frame", "seal", "glass", "paint", "bracket", "interior", "paving")


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def stable_seed(seed, name):
    # Blender integer ID properties are signed 32-bit on the tested runtime.
    return int(hashlib.sha256(f"{seed}:{name}".encode()).hexdigest()[:8], 16) & 0x7fffffff


def read_config(path=None):
    cfg = json.loads(DEFAULTS.read_text())
    supplied = json.loads(Path(path).read_text()) if path else {}
    unknown = set(supplied) - set(cfg)
    if unknown:
        raise ValueError(f"Unknown parameters: {sorted(unknown)}")
    # A partial update starts from this assembly's accepted saved configuration.
    # A fresh assembly starts from the bundled defaults.
    assembly = supplied.get("assembly_id",cfg["assembly_id"])
    anchor = find_owned(bpy.data.objects,assembly,"mapping-anchor")
    if anchor and anchor.get("config_json"):
        cfg.update(json.loads(anchor["config_json"]))
    if path:
        cfg.update(supplied)
    validate_config(cfg)
    return cfg


def validate_config(c):
    defaults = json.loads(DEFAULTS.read_text())
    if set(c) != set(defaults):
        raise ValueError("Config keys must match the supplied schema; merge with read_config().")
    if c["schema_version"] != "1.0" or not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", c["assembly_id"]):
        raise ValueError("Unsupported schema or invalid assembly_id.")
    for k, v in c.items():
        if k.endswith("_m") or k == "paint_fade":
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError(f"{k} must be a finite number.")
    if isinstance(c["seed"], bool) or not isinstance(c["seed"], int):
        raise ValueError("seed must be an integer.")
    w, h, t = c["width_m"], c["height_m"], c["wall_thickness_m"]
    ww, wh, sx = c["window_width_m"], c["window_height_m"], c["window_center_x_m"]
    s, p = c["window_sill_z_m"], c["plinth_height_m"]
    if not (2.8 <= w <= 12 and 2.6 <= h <= 8 and .14 <= t <= .6):
        raise ValueError("Study supports width 2.8–12 m, height 2.6–8 m, wall .14–.6 m.")
    if not (.12 <= p <= .6 and .65 <= ww <= 4 and .65 <= wh <= 3):
        raise ValueError("Unsupported plinth or opening dimensions.")
    if sx - ww / 2 < -w / 2 + .25 or sx + ww / 2 > w / 2 - .65:
        raise ValueError("Opening needs a .25 m left pier and .65 m right service pier.")
    if not (s > p + .2 and s + wh < h - .3):
        raise ValueError("Opening must fit above plinth and below roof edge.")
    if not (.035 <= c["frame_profile_m"] <= .09 and .04 <= c["frame_depth_m"] <= .12):
        raise ValueError("Unsupported frame profile or depth.")
    if not (.04 <= c["frame_setback_m"] and c["frame_setback_m"] + c["frame_depth_m"] < t):
        raise ValueError("Frame must fit inside the host wall.")
    if not (.15 <= c["panel_width_m"] <= 1.2 and .15 <= c["panel_height_m"] <= .9):
        raise ValueError("Unsupported panel module.")
    if not (.003 <= c["panel_joint_m"] <= .015 and .012 <= c["panel_thickness_m"] <= .06):
        raise ValueError("Unsupported panel joint or thickness.")
    for span,module in ((w,c["panel_width_m"]),(h-p,c["panel_height_m"])):
        remainder = span % module
        if 1e-7 < remainder < c["panel_joint_m"]+.008:
            raise ValueError("Module layout leaves a narrow edge sliver; adjust span or module.")
    if not (.65 <= c["interior_depth_m"] <= 3 and .18 <= c["service_right_margin_m"] <= .45):
        raise ValueError("Unsupported interior depth or service margin.")
    if not 0 <= c["paint_fade"] <= .3:
        raise ValueError("paint_fade must be between 0 and .3.")
    if not isinstance(c["material_bindings"], dict) or set(c["material_bindings"]) - set(ROLES):
        raise ValueError("material_bindings maps known roles to existing material names.")
    for role, name in c["material_bindings"].items():
        if not isinstance(name, str) or not bpy.data.materials.get(name):
            raise ValueError(f"Material for {role} does not exist: {name!r}")


def tagged(data, assembly, role=None):
    data["jw_owner"] = OWNER
    data["jw_assembly"] = assembly
    if role:
        data["jw_role"] = role
    return data


def find_owned(pool, assembly, role):
    matches = [x for x in pool if x.get("jw_owner") == OWNER and
               x.get("jw_assembly") == assembly and x.get("jw_role") == role]
    if len(matches) > 1:
        raise ValueError(f"Duplicate owned identity: {assembly}/{role}")
    return matches[0] if matches else None


def collection_for(assembly):
    col = find_owned(bpy.data.collections, assembly, "assembly")
    if col is None:
        col = tagged(bpy.data.collections.new(f"JW::{assembly}"), assembly, "assembly")
        bpy.context.scene.collection.children.link(col)
    return col


def mesh_digest(mesh):
    return digest({"v": [[round(x, 7) for x in v.co] for v in mesh.vertices],
                   "f": [list(f.vertices) for f in mesh.polygons]})


def box(bounds):
    x0, x1, y0, y1, z0, z1 = bounds
    if min(x1-x0, y1-y0, z1-z0) <= 0:
        raise ValueError(f"Degenerate construction region: {bounds}")
    v = [(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),
         (x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
    f = [(0,3,2,1),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]
    return v, f


def joined(meshes):
    verts, faces = [], []
    for v, f in meshes:
        offset = len(verts)
        verts.extend(v)
        faces.extend(tuple(i+offset for i in face) for face in f)
    return verts, faces


def x_profile(x0, x1, yz):
    """Extrude a connected YZ cross-section; concave caps are deliberate n-gons."""
    area = sum(yz[i][0]*yz[(i+1)%len(yz)][1]-yz[(i+1)%len(yz)][0]*yz[i][1] for i in range(len(yz)))
    if area < 0:
        yz = list(reversed(yz))
    n = len(yz)
    v = [(x,y,z) for x in (x0,x1) for y,z in yz]
    f = [tuple(reversed(range(n))), tuple(range(n,2*n))]
    f += [(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
    return v, f


def rectangle_minus(rect, opening):
    """Partition a rectangle around a void, without overlapping pieces."""
    x0,x1,z0,z1 = rect
    a,b,c,d = opening
    a,b,c,d = max(x0,a),min(x1,b),max(z0,c),min(z1,d)
    if a >= b or c >= d:
        return [rect]
    pieces = [(x0,a,z0,z1),(b,x1,z0,z1),(a,b,z0,c),(a,b,d,z1)]
    return [p for p in pieces if p[1]-p[0] > 1e-6 and p[3]-p[2] > 1e-6]


def tube(path, radius, wall=.003, segments=20):
    """Closed-wall tube with open bore; tangent frames follow a short coplanar route."""
    pts = [Vector(p) for p in path]
    verts = []
    for j,p in enumerate(pts):
        tangent = (pts[min(j+1,len(pts)-1)]-pts[max(0,j-1)]).normalized()
        u = Vector((1,0,0))
        if abs(tangent.dot(u)) > .98:
            u = Vector((0,1,0))
        u = (u-tangent*u.dot(tangent)).normalized()
        v = tangent.cross(u).normalized()
        for r in (radius, radius-wall):
            verts += [tuple(p+r*(math.cos(2*math.pi*i/segments)*u +
                                    math.sin(2*math.pi*i/segments)*v)) for i in range(segments)]
    faces = []
    for j in range(len(pts)-1):
        for i in range(segments):
            k = (i+1)%segments
            a,b = j*2*segments,(j+1)*2*segments
            faces += [(a+i,a+k,b+k,b+i),
                      (a+segments+k,a+segments+i,b+segments+i,b+segments+k)]
    for j in (0,len(pts)-1):
        a = j*2*segments
        for i in range(segments):
            k = (i+1)%segments
            face = (a+i,a+segments+i,a+segments+k,a+k)
            faces.append(face if j == 0 else tuple(reversed(face)))
    return verts, faces


class Builder:
    def __init__(self, config):
        self.c = config
        self.a = config["assembly_id"]
        self.col = collection_for(self.a)
        self.changed, self.created, self.unchanged, self.removed = [], [], [], []
        self.used = set()
        self.anchor = find_owned(bpy.data.objects, self.a, "mapping-anchor")
        if self.anchor is None:
            self.anchor = tagged(bpy.data.objects.new(f"JW::{self.a}::mapping-anchor", None), self.a, "mapping-anchor")
            self.col.objects.link(self.anchor)
            self.anchor["persistent_id"] = f"{self.a}/mapping-anchor"
            self.anchor["project_seed"] = config["seed"]
            self.anchor.empty_display_size = .15
        if self.anchor.get("project_seed") != config["seed"]:
            raise ValueError("Existing seed is immutable. Use a new assembly_id for a reseeded specimen.")
        if any(abs(s-1) > 1e-6 for s in self.anchor.scale):
            raise ValueError("Mapping anchor must retain unit scale; use dimensional parameters.")
        self.materials = {role: self.material(role) for role in ROLES}

    def material(self, role):
        if role in self.c["material_bindings"]:
            return bpy.data.materials[self.c["material_bindings"][role]]
        m = find_owned(bpy.data.materials, self.a, role)
        if m is None:
            m = tagged(bpy.data.materials.new(f"JW::{self.a}::diagnostic::{role}"), self.a, role)
            m["material_seed"] = stable_seed(self.c["seed"], role)
        settings = {"role": role, "version": VERSION, "seed": m["material_seed"],
                    "fade": self.c["paint_fade"] if role == "paint" else None,
                    "glass_model": "diagnostic-thin-sheet" if role == "glass" else None}
        if m.get("jw_recipe") == digest(settings):
            return m
        m.use_nodes = True
        n, links = m.node_tree.nodes, m.node_tree.links
        n.clear()
        out = n.new("ShaderNodeOutputMaterial")
        p = n.new("ShaderNodeBsdfPrincipled")
        out.location = (620,0)
        p.location = (340,0)
        links.new(p.outputs["BSDF"],out.inputs["Surface"])
        palette = {
            "core": ((.34,.35,.32),.8,0), "cladding": ((.49,.52,.46),.54,0),
            "plinth": ((.23,.25,.23),.78,0), "frame": ((.13,.145,.14),.3,.72),
            "seal": ((.028,.032,.03),.86,0), "glass": ((.94,.98,.97),.075,0),
            "paint": ((.22,.28,.255),.49,0), "bracket": ((.26,.285,.27),.47,.55),
            "interior": ((.49,.44,.34),.82,0), "paving": ((.29,.29,.265),.86,0)}
        color,rough,metal = palette[role]
        if role == "paint":
            color = tuple(x*(1-self.c["paint_fade"])+.55*self.c["paint_fade"] for x in color)
        p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
        p.inputs["Base Color"].default_value = (*color,1)
        m.diffuse_color = (*color,1)
        tex = n.new("ShaderNodeTexCoord")
        tex.object = self.anchor
        tex.location = (-750,0)
        noise = n.new("ShaderNodeTexNoise")
        noise.noise_dimensions = "4D"
        noise.inputs["Scale"].default_value = 3.5 if role == "cladding" else 5.0
        noise.inputs["W"].default_value = (m["material_seed"] % 10000)/101.0
        noise.inputs["Detail"].default_value = 2
        noise.location = (-540,0)
        links.new(tex.outputs["Object"],noise.inputs["Vector"])
        ramp = n.new("ShaderNodeValToRGB")
        ramp.location = (-280,60)
        ramp.color_ramp.elements[0].color = (*(x*.965 for x in color),1)
        ramp.color_ramp.elements[1].color = (*(min(1,x*1.035) for x in color),1)
        links.new(noise.outputs["Fac"],ramp.inputs["Fac"])
        links.new(ramp.outputs["Color"],p.inputs["Base Color"])
        if role == "bracket":
            # A small eligible service-hardware region only; no global rust layer.
            ramp.color_ramp.elements[0].position = .26
            ramp.color_ramp.elements[0].color = (.20,.085,.034,1)
            ramp.color_ramp.elements[1].position = .37
            metal_map = n.new("ShaderNodeMapRange")
            metal_map.inputs["From Min"].default_value = .26
            metal_map.inputs["From Max"].default_value = .37
            metal_map.inputs["To Min"].default_value = 0
            metal_map.inputs["To Max"].default_value = metal
            links.new(noise.outputs["Fac"],metal_map.inputs["Value"])
            links.new(metal_map.outputs["Result"],p.inputs["Metallic"])
        if role in ("core","cladding","plinth","paving"):
            fine = n.new("ShaderNodeTexNoise")
            fine.location = (-510,-260)
            fine.inputs["Scale"].default_value = 95 if role != "paving" else 65
            fine.inputs["Detail"].default_value = 2
            links.new(tex.outputs["Object"],fine.inputs["Vector"])
            bump = n.new("ShaderNodeBump")
            bump.location = (80,-180)
            bump.inputs["Strength"].default_value = .15
            bump.inputs["Distance"].default_value = .0006
            links.new(fine.outputs["Fac"],bump.inputs["Height"])
            links.new(bump.outputs["Normal"],p.inputs["Normal"])
        if role == "glass":
            # A clearly labeled thin-sheet inspection proxy: white reflection lobe
            # mixed with transparency by Fresnel. No refraction or caustic claim.
            p.inputs["Transmission Weight"].default_value = 0
            p.inputs["Metallic"].default_value = 1
            p.inputs["Roughness"].default_value = .025
            links.remove(p.inputs["Base Color"].links[0])
            p.inputs["Base Color"].default_value = (.98,.98,.98,1)
            fresnel = n.new("ShaderNodeFresnel")
            fresnel.inputs["IOR"].default_value = 1.45
            transparent = n.new("ShaderNodeBsdfTransparent")
            mix = n.new("ShaderNodeMixShader")
            links.new(fresnel.outputs["Fac"],mix.inputs[0])
            links.new(transparent.outputs["BSDF"],mix.inputs[1])
            links.new(p.outputs["BSDF"],mix.inputs[2])
            links.new(mix.outputs[0],out.inputs["Surface"])
        m["jw_recipe"] = digest(settings)
        m["provenance"] = "authored diagnostic procedural; not scanned or measured"
        if role == "glass":
            m["provenance"] = "authored diagnostic thin-sheet Fresnel/transparency proxy; no refraction or caustics"
        m["mapping_anchor_id"] = self.anchor["persistent_id"]
        m["mapping_units"] = "meters in assembly anchor coordinates"
        return m

    def part(self, role, geometry, material, bevel=0):
        self.used.add(role)
        verts,faces = geometry
        spec = digest({"v":verts,"f":faces,"bevel":bevel})
        obj = find_owned(bpy.data.objects, self.a, role)
        if obj is not None and obj.type != "MESH":
            raise ValueError(f"Owned part has unexpected type: {role}")
        if obj is not None and obj.get("jw_geometry_actual") != mesh_digest(obj.data):
            raise ValueError(f"Generated mesh was edited manually: {role}; reconcile or use a new assembly_id.")
        if obj is not None and (obj.parent != self.anchor or any(abs(v-(1 if i == j else 0)) > 1e-6
                                   for i,row in enumerate(obj.matrix_basis) for j,v in enumerate(row))):
            raise ValueError(f"Generated part transform was edited: {role}; move the mapping anchor instead.")
        changed = obj is None or obj.get("jw_spec") != spec
        if obj is None:
            empty_mesh = tagged(bpy.data.meshes.new(f"JW::{self.a}::{role}::initial"),self.a,role)
            obj = tagged(bpy.data.objects.new(f"JW::{self.a}::{role}", empty_mesh),self.a,role)
            self.col.objects.link(obj)
            obj["persistent_id"] = f"{self.a}/{role}"
            obj["variation_seed"] = stable_seed(self.c["seed"], role)
            self.created.append(role)
        elif changed:
            self.changed.append(role)
        else:
            self.unchanged.append(role)
        if changed:
            old = obj.data
            mesh = tagged(bpy.data.meshes.new(f"{obj.name}::mesh"), self.a, role)
            mesh.from_pydata(verts, [], faces)
            if mesh.validate(verbose=False):
                raise ValueError(f"Invalid generated mesh: {role}")
            bm = bmesh.new()
            bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            bm.to_mesh(mesh)
            bm.free()
            mesh.update()
            obj.data = mesh
            obj["jw_geometry_actual"] = mesh_digest(mesh)
            if old is not None and old.users == 0 and old.get("jw_owner") == OWNER:
                bpy.data.meshes.remove(old)
            obj["jw_spec"] = spec
            edge = obj.modifiers.get("JW edge profile")
            if bevel:
                edge = edge or obj.modifiers.new("JW edge profile", "BEVEL")
                edge.width,edge.segments = bevel,2
            elif edge:
                obj.modifiers.remove(edge)
        obj.parent = self.anchor
        target = self.materials[material]
        if len(obj.data.materials) != 1 or obj.data.materials[0] != target:
            obj.data.materials.clear()
            obj.data.materials.append(target)
        obj["material_role"] = material
        return obj

    def cuboid(self, role, bounds, mat, bevel=.001):
        return self.part(role, box(bounds), mat, bevel)

    def finish(self):
        stale = [o for o in bpy.data.objects if o.get("jw_owner") == OWNER and
                 o.get("jw_assembly") == self.a and o.get("jw_role") not in self.used and
                 o.get("jw_role") != "mapping-anchor" and o.type == "MESH" and
                 o.get("jw_spec")]
        for o in stale:
            if o.get("jw_geometry_actual") != mesh_digest(o.data):
                raise ValueError(f"Stale generated mesh has manual edits: {o.name}; reconcile first.")
            self.removed.append(o["jw_role"])
            mesh = o.data
            bpy.data.objects.remove(o, do_unlink=True)
            if mesh.users == 0 and mesh.get("jw_owner") == OWNER:
                bpy.data.meshes.remove(mesh)
        self.anchor["config_json"] = json.dumps(self.c,sort_keys=True)
        self.anchor["generator_version"] = VERSION
        return {"created":sorted(self.created),"updated":sorted(self.changed),
                "unchanged":sorted(self.unchanged),"removed":sorted(self.removed)}


def build_assembly(config):
    """Update only this generator's explicitly tagged assembly; returns a change record."""
    validate_config(config)
    if abs(bpy.context.scene.unit_settings.scale_length-1) > 1e-6:
        raise ValueError("The specimen requires scene scale_length 1. Use a separate meter-scale candidate file.")
    b = Builder(copy.deepcopy(config))
    c = b.c
    w,h,t = c["width_m"],c["height_m"],c["wall_thickness_m"]
    p,s = c["plinth_height_m"],c["window_sill_z_m"]
    wl,wr = c["window_center_x_m"]-c["window_width_m"]/2,c["window_center_x_m"]+c["window_width_m"]/2
    wh = s+c["window_height_m"]
    front = -.012-c["panel_thickness_m"]
    # Four disjoint wall regions make the opening real, including in oblique views.
    for name,x0,x1,z0,z1 in (("left",-w/2,wl,p,h),("right",wr,w/2,p,h),
                              ("below",wl,wr,p,s),("above",wl,wr,wh,h)):
        b.cuboid(f"wall.{name}",(x0,x1,0,t,z0,z1),"core",.001)
    b.cuboid("plinth",(-w/2,w/2,front-.012,t,0,p),"plinth",.003)
    # Every module retains its row/column identity; clipping follows the opening.
    pw,ph,joint = c["panel_width_m"],c["panel_height_m"],c["panel_joint_m"]
    for row in range(math.ceil((h-p)/ph)):
        for col in range(math.ceil(w/pw)):
            x0,x1 = -w/2+col*pw+joint/2,min(w/2,-w/2+(col+1)*pw)-joint/2
            z0,z1 = p+row*ph+joint/2,min(h,p+(row+1)*ph)-joint/2
            rects = rectangle_minus((x0,x1,z0,z1),(wl,wr,s,wh))
            if rects:
                b.part(f"cladding.r{row:03d}.c{col:03d}",joined(box((a,bb,front,-.012,d,e))
                       for a,bb,d,e in rects),"cladding",.0007)
    # Reveals terminate the exposed wall edges; no panel hides the cavity.
    b.cuboid("reveal.left",(wl,wl+.018,front,t,s,wh),"core")
    b.cuboid("reveal.right",(wr-.018,wr,front,t,s,wh),"core")
    b.cuboid("reveal.head",(wl+.018,wr-.018,front,t,wh-.018,wh),"core")
    sill = [(front-.105,s+.012),(t,s+.035),(t,s-.025),
            (front-.025,s-.025),(front-.025,s-.012),
            (front-.040,s-.012),(front-.040,s-.025),(front-.105,s-.025)]
    b.part("window.sill",x_profile(wl-.055,wr+.055,sill),"core",.001)
    head = [(front-.075,wh+.035),(.02,wh+.055),(.02,wh+.11),
            (.025,wh+.11),(.025,wh+.050),(front-.070,wh+.030),
            (front-.070,wh+.005),(front-.075,wh+.005)]
    b.part("window.head-flashing",x_profile(wl-.055,wr+.055,head),"paint",.0005)
    fx0,fx1,fz0,fz1 = wl+.026,wr-.026,s+.040,wh-.026
    fy,fd,fp = c["frame_setback_m"],c["frame_depth_m"],c["frame_profile_m"]
    ring = lambda a,bb,d,e,y0,y1,q: joined([box((a,a+q,y0,y1,d,e)),box((bb-q,bb,y0,y1,d,e)),
                                          box((a+q,bb-q,y0,y1,d,d+q)),box((a+q,bb-q,y0,y1,e-q,e))])
    b.part("window.frame",ring(fx0,fx1,fz0,fz1,fy,fy+fd,fp),"frame",.0015)
    b.part("window.perimeter-seal",ring(fx0-.008,fx1+.008,fz0-.008,fz1+.008,fy-.003,fy+.006,.009),"seal",.0003)
    b.cuboid("window.sill-bed-seal",(fx0,fx1,fy-.004,fy+fd+.004,s+.023,s+.041),"seal",.0003)
    middle = (fx0+fx1)/2
    b.cuboid("window.mullion",(middle-.018,middle+.018,fy+.013,fy+fd+.005,fz0+fp,fz1-fp),"frame",.001)
    for side,a,bb in (("left",fx0+fp,middle-.018),("right",middle+.018,fx1-fp)):
        b.part(f"window.sash.{side}",ring(a,bb,fz0+fp,fz1-fp,fy+.023,fy+fd,.020),"frame",.0008)
        b.part(f"window.gasket.{side}",ring(a+.018,bb-.018,fz0+fp+.018,fz1-fp-.018,fy+.037,fy+.045,.006),"seal",.0002)
        b.cuboid(f"window.glass.{side}",(a+.022,bb-.022,fy+.044,fy+.050,fz0+fp+.022,fz1-fp-.022),"glass",0)
    # Explicitly authored room proxy, bounded so the opening cannot see through an empty shell.
    depth = c["interior_depth_m"]
    b.cuboid("interior.back",(wl-.25,wr+.25,t+depth,t+depth+.06,.12,h-.10),"interior")
    b.cuboid("interior.left",(wl-.30,wl-.25,t,t+depth,.12,h-.10),"interior")
    b.cuboid("interior.right",(wr+.25,wr+.30,t,t+depth,.12,h-.10),"interior")
    b.cuboid("interior.floor",(wl-.30,wr+.30,t,t+depth,.08,.12),"interior")
    b.cuboid("interior.ceiling",(wl-.30,wr+.30,t,t+depth,h-.10,h-.06),"interior")
    for i in range(5):
        zz = wh-.10-i*.055
        b.cuboid(f"interior.blind.{i:02d}",(fx0+.025,fx1-.025,t+.045,t+.075,zz-.018,zz),"interior",.0005)
    # A shallow roof falls toward the front; U-channel drains to the service pier.
    roof_back = t+depth+.08
    b.part("roof.deck",x_profile(-w/2-.045,w/2+.045,[(-.125,h+.028),(roof_back,h+.108),
                           (roof_back,h+.055),(-.125,h-.025)]),"paint",.001)
    b.cuboid("roof.fascia",(-w/2,w/2,-.035,.010,h-.12,h+.018),"paint")
    dx,dy = w/2-c["service_right_margin_m"],-.164
    gx0,gx1 = -w/2-.03,w/2+.03
    def gutter_box(x0,x1,y0,y1,z0,z1):
        if x0 < dx < x1:
            return joined((gutter_box(x0,dx,y0,y1,z0,z1),gutter_box(dx,x1,y0,y1,z0,z1)))
        v,f = box((x0,x1,y0,y1,z0,z1))
        return [(x,y,z-.018*((x-gx0)/(dx-gx0) if x <= dx else (gx1-x)/(gx1-dx))) for x,y,z in v],f
    b.part("roof.gutter.front",gutter_box(gx0,gx1,-.236,-.230,h-.060,h+.035),"paint",.0007)
    b.part("roof.gutter.back",gutter_box(gx0,gx1,-.098,-.092,h-.060,h+.035),"paint",.0007)
    for side,a,bb in (("left",gx0,dx-.044),("right",dx+.044,gx1)):
        b.part(f"roof.gutter.bottom.{side}",gutter_box(a,bb,-.230,-.098,h-.060,h-.054),"paint",.0005)
    for side,a,bb in (("front",-.230,dy-.044),("back",dy+.044,-.098)):
        b.part(f"roof.gutter.outlet-edge.{side}",gutter_box(dx-.044,dx+.044,a,bb,h-.060,h-.054),"paint",.0004)
    for side,x in (("left",gx0),("right",gx1-.006)):
        b.part(f"roof.gutter.end.{side}",gutter_box(x,x+.006,-.236,-.092,h-.060,h+.035),"paint",.0005)
    pipe_top = h-.060-.018
    b.part("service.downpipe",tube([(dx,dy,pipe_top+.005),(dx,dy,.30),(dx,dy-.025,.22),
                    (dx,dy-.105,.14),(dx,dy-.165,.10),(dx,dy-.165,.018)],.041),"paint",.0005)
    b.part("service.inlet-collar",tube([(dx,dy,pipe_top-.035),(dx,dy,pipe_top+.006)],.048,.007),"paint",.0004)
    b.part("service.roof-outlet-flange",tube([(dx,dy,pipe_top+.003),(dx,dy,pipe_top+.008)],.064,.023),"paint",.0003)
    for i,z in enumerate((.62,h*.48,h-.48)):
        b.cuboid(f"service.bracket.{i}.plate",(dx-.045,dx+.045,front-.014,front,z-.048,z+.048),"bracket",.001)
        b.cuboid(f"service.bracket.{i}.stand-off",(dx-.012,dx+.012,dy+.038,front-.012,z-.012,z+.012),"bracket",.001)
        b.part(f"service.bracket.{i}.clamp",tube([(dx,dy,z-.014),(dx,dy,z+.014)],.047,.005),"bracket",.0005)
    # Paving has a real receiver opening; the pipe terminates inside it.
    inlet = (dx-.15,dx+.15,dy-.34,dy-.035)
    ground = (-w/2-.5,w/2+.5,-1.1,roof_back+.20)
    for i,(a,bb,d,e) in enumerate(rectangle_minus(ground,inlet)):
        b.cuboid(f"ground.substrate.{i}",(a,bb,d,e,-.14,-.012),"plinth",.001)
    step=.65
    for row in range(math.ceil((ground[3]-ground[2])/step)):
        for col in range(math.ceil((ground[1]-ground[0])/step)):
            rect = (ground[0]+col*step+.002,min(ground[1],ground[0]+(col+1)*step)-.002,
                    ground[2]+row*step+.002,min(ground[3],ground[2]+(row+1)*step)-.002)
            parts = rectangle_minus(rect,inlet)
            if parts:
                b.part(f"ground.paving.r{row:03d}.c{col:03d}",joined(box((a,bb,d,e,-.012,0)) for a,bb,d,e in parts),"paving",.0007)
    a,bb,d,e = inlet
    b.cuboid("service.inlet-basin",(a,bb,d,e,-.13,-.09),"seal",0)
    b.part("service.inlet-rim",joined([box((a,a+.018,d,e,-.09,.008)),box((bb-.018,bb,d,e,-.09,.008)),
                                      box((a+.018,bb-.018,d,d+.018,-.09,.008)),box((a+.018,bb-.018,e-.018,e,-.09,.008))]),"bracket",.001)
    for i,x in enumerate((dx-.10,dx-.066,dx+.066,dx+.10)):
        b.cuboid(f"service.inlet-grate.{i}",(x-.004,x+.004,d+.018,e-.018,-.008,.006),"bracket",.0005)
    changes = b.finish()
    bpy.context.view_layer.update()
    return {"config":copy.deepcopy(c),"changes":changes,"assembly_id":b.a,
            "object_count":len(b.used)+1,"mapping_anchor_id":b.anchor["persistent_id"],
            "opening": {"rough_bounds_xz_m":[wl,wr,s,wh],"core_void":True},
            "materials": {role:{"name":m.name,"seed":m.get("material_seed"),
                              "provenance":m.get("provenance","supplied existing material; not independently verified")}
                          for role,m in b.materials.items()}}


def look_at(obj, target):
    obj.rotation_euler = (Vector(target)-obj.location).to_track_quat("-Z","Y").to_euler()


def section_collection(config):
    """Cut derived copies at an X plane. Source parts and their materials stay intact."""
    assembly = config["assembly_id"]
    role = "review.section.geometry"
    col = find_owned(bpy.data.collections,assembly,role)
    if col is None:
        col = tagged(bpy.data.collections.new(f"JW::{assembly}::section-copies"),assembly,role)
    # This derived-only collection is rebuilt; never remove an unowned object in it.
    for obj in list(col.objects):
        if obj.get("jw_owner") == OWNER and obj.get("jw_assembly") == assembly and obj.get("jw_role","").startswith("review.section.copy."):
            mesh = obj.data
            bpy.data.objects.remove(obj,do_unlink=True)
            if mesh.users == 0 and mesh.get("jw_owner") == OWNER:
                bpy.data.meshes.remove(mesh)
    cap = find_owned(bpy.data.materials,assembly,"review.section.cap")
    if cap is None:
        cap = tagged(bpy.data.materials.new(f"JW::{assembly}::section-cut"),assembly,"review.section.cap")
        cap.diffuse_color = (.38,.15,.075,1)
        cap.use_nodes = True
        p = cap.node_tree.nodes.get("Principled BSDF")
        p.inputs["Base Color"].default_value = cap.diffuse_color
        p.inputs["Roughness"].default_value = .9
        cap["provenance"] = "technical cut-surface display color; not an architectural material"
    cut_x = config["window_center_x_m"]-.12
    originals = [o for o in collection_for(assembly).objects if o.type == "MESH" and o.get("jw_owner") == OWNER and o.get("jw_spec")]
    for original in originals:
        bm = bmesh.new()
        bm.from_mesh(original.data)
        bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=1e-6,
                              plane_co=(cut_x,0,0),plane_no=(1,0,0),clear_inner=True,clear_outer=False)
        boundary = [e for e in bm.edges if e.is_boundary and all(abs(v.co.x-cut_x)<1e-5 for v in e.verts)]
        if boundary:
            filled = bmesh.ops.holes_fill(bm,edges=boundary,sides=0)
            for face in filled["faces"]:
                face.material_index = len(original.data.materials)
        if bm.faces:
            mesh = tagged(bpy.data.meshes.new(f"{original.name}::section-mesh"),assembly,f"review.section.copy.{original['jw_role']}")
            bm.to_mesh(mesh)
            for mat in original.data.materials:
                mesh.materials.append(mat)
            mesh.materials.append(cap)
            obj = tagged(bpy.data.objects.new(f"{original.name}::section",mesh),assembly,f"review.section.copy.{original['jw_role']}")
            obj.parent = original.parent
            obj.matrix_basis = original.matrix_basis.copy()
            obj["source_persistent_id"] = original["persistent_id"]
            col.objects.link(obj)
        bm.free()
    col["cut_plane_x_m"] = cut_x
    col["kind"] = "derived clipped copies; retained side x >= plane"
    return col


def make_review_scenes(config, resolution=640, samples=32):
    """Separate scenes prevent diagnostic cameras/lights/settings altering source scenes."""
    assembly = config["assembly_id"]
    collection = collection_for(assembly)
    anchor = find_owned(bpy.data.objects,assembly,"mapping-anchor")
    bpy.context.view_layer.update()
    w,h = config["width_m"],config["height_m"]
    section = section_collection(config)
    output = {}
    setups = {
        "neutral": ((.1,-9.5,3.55),(0,.02,h*.47),"neutral"),
        "intended": ((.1,-9.5,3.55),(0,.02,h*.47),"intended"),
        "oblique": ((6.4,-8.8,5.2),(0,.05,h*.48),"neutral"),
        "section": ((-7.5,-6.5,4.3),(.65,.45,h*.48),"neutral"),
    }
    for name,(camera_pos,target,lighting) in setups.items():
        scene = find_owned(bpy.data.scenes, assembly, f"review.{name}")
        if scene is None:
            scene = tagged(bpy.data.scenes.new(f"JW::{assembly}::{name}"),assembly,f"review.{name}")
            scene.collection.children.link(section if name == "section" else collection)
        scene.render.engine = "CYCLES"
        scene.cycles.device = "CPU"
        scene.cycles.samples = samples
        # CPU builds may omit OpenImageDenoise; this diagnostic requires no add-on.
        scene.cycles.use_denoising = False
        scene.cycles.max_bounces = 8
        scene.cycles.transmission_bounces = 6
        scene.render.resolution_x = resolution
        scene.render.resolution_y = int(resolution*.8)
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
        scene.view_settings.exposure = 0
        scene.unit_settings.system = "METRIC"
        scene.unit_settings.scale_length = 1
        world = find_owned(bpy.data.worlds,assembly,f"review.{name}.world")
        if world is None:
            world = tagged(bpy.data.worlds.new(f"JW::{assembly}::{name}.world"),assembly,f"review.{name}.world")
        world.use_nodes = True
        world.node_tree.nodes["Background"].inputs["Color"].default_value = (.67,.72,.78,1)
        world.node_tree.nodes["Background"].inputs["Strength"].default_value = .5 if lighting == "neutral" else .24
        scene.world = world
        cam = find_owned(bpy.data.objects,assembly,f"review.{name}.camera")
        if cam is None:
            cam = tagged(bpy.data.objects.new(f"JW::{assembly}::{name}.camera",bpy.data.cameras.new(f"JW::{assembly}::{name}.camera")),assembly,f"review.{name}.camera")
            scene.collection.objects.link(cam)
        cam.location = anchor.matrix_world @ Vector(camera_pos)
        look_at(cam,anchor.matrix_world @ Vector(target))
        cam.data.type = "ORTHO"
        cam.data.ortho_scale = max(w*(1.46 if name == "oblique" else 1.30),h*1.5)
        cam.data.lens = 50
        scene.camera = cam
        for idx,(pos,power,size,color) in enumerate(
            [((-3,-4,7),1100,5,(1,1,1)),((4,-1,5),650,4,(.91,.95,1))] if lighting == "neutral" else
            [((-3.5,-4,6),1450,2.8,(1,.78,.53)),((4,-1,5),400,4,(.70,.82,1))]):
            role = f"review.{name}.light.{idx}"
            light = find_owned(bpy.data.objects,assembly,role)
            if light is None:
                light = tagged(bpy.data.objects.new(f"JW::{assembly}::{role}",bpy.data.lights.new(f"JW::{assembly}::{role}","AREA")),assembly,role)
                scene.collection.objects.link(light)
            light.location = anchor.matrix_world @ Vector(pos)
            look_at(light,anchor.matrix_world @ Vector((0,0,h*.5)))
            light.data.energy,light.data.size,light.data.color = power,size,color
        scene["evidence_kind"] = "authored diagnostic assembly; actual Blender render; no reference match"
        output[name] = scene
    return output


def snapshot(assembly):
    """Covered source meshes, identities, material seeds, mapping transform; not full state."""
    items = {}
    for o in bpy.data.objects:
        if o.get("jw_owner") == OWNER and o.get("jw_assembly") == assembly and o.get("jw_spec"):
            items[o["persistent_id"]] = {"geometry":mesh_digest(o.data),
                "seed":o.get("variation_seed"),"materials":[m.name if m else None for m in o.data.materials],
                "matrix":[round(v,7) for row in o.matrix_world for v in row]}
    anchor = find_owned(bpy.data.objects,assembly,"mapping-anchor")
    return {"objects":items,"anchor_matrix":[round(v,7) for row in anchor.matrix_world for v in row],
            "materials":{m.name:{"seed":m.get("material_seed"),"recipe":m.get("jw_recipe")} for m in bpy.data.materials
                         if m.get("jw_owner") == OWNER and m.get("jw_assembly") == assembly and m.get("jw_role") in ROLES}}


def output_path(value):
    """Reject output symlink components before resolving them or creating data."""
    path = Path(value).expanduser().absolute()
    for component in (path,*path.parents):
        if component.is_symlink():
            raise ValueError(f"Output paths cannot contain symbolic links: {component}")
    return path.resolve()


def save_candidate_exclusive(out):
    """Stage in the destination directory, then publish without replacing a target."""
    # Same directory keeps Blender's remapped relative dependencies valid after publication.
    # The exclusive link fails if another process creates the final name during rendering.
    fd,name = tempfile.mkstemp(prefix=f".{out.stem}-",suffix=".blend",dir=out.parent)
    os.close(fd)
    temporary = Path(name)
    try:
        bpy.ops.wm.save_as_mainfile(filepath=str(temporary),copy=True,check_existing=True)
        candidate_sha = hashlib.sha256(temporary.read_bytes()).hexdigest()
        os.link(temporary,out)
        return candidate_sha
    finally:
        temporary.unlink(missing_ok=True)
        for i in range(1,bpy.context.preferences.filepaths.save_version+1):
            Path(str(temporary)+str(i)).unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode",required=True,choices=["candidate"])
    parser.add_argument("--output",required=True)
    parser.add_argument("--report",required=True)
    parser.add_argument("--config")
    parser.add_argument("--render-dir")
    parser.add_argument("--resolution",type=int,default=640)
    parser.add_argument("--samples",type=int,default=32)
    parser.add_argument("--operation-id",required=True)
    args = parser.parse_args(argv)
    out,report = output_path(args.output),output_path(args.report)
    source = Path(bpy.data.filepath).resolve() if bpy.data.filepath else None
    inputs = {p for p in (source,Path(args.config).resolve() if args.config else None,DEFAULTS) if p}
    if out.suffix != ".blend" or report.suffix != ".json":
        raise ValueError("Output must be .blend and report .json.")
    if out == report or out in inputs or report in inputs:
        raise ValueError("Candidate/report paths collide with each other or an input.")
    if out.exists() or report.exists():
        raise FileExistsError("Use fresh candidate and report paths; existing files are never overwritten.")
    if not (128 <= args.resolution <= 2048 and 4 <= args.samples <= 256):
        raise ValueError("Resolution must be 128–2048 and samples 4–256.")
    render_dir = output_path(args.render_dir) if args.render_dir else None
    if render_dir and render_dir.exists():
        raise FileExistsError("Use a fresh render directory.")
    cfg = read_config(args.config)
    source_sha = hashlib.sha256(source.read_bytes()).hexdigest() if source else None
    result = build_assembly(cfg)
    scenes = make_review_scenes(cfg,args.resolution,args.samples)
    result.update({"schema_version":"1.0","generator_version":VERSION,"operation_id":args.operation_id,
        "run_id":str(uuid.uuid4()),"status":"executed","blender_version":bpy.app.version_string,
        "source":str(source) if source else None,"source_sha256_before":source_sha,
        "candidate":str(out),"kind":"authored construction diagnostic; no reference or scanned material claim",
        "renders":{},"snapshot":snapshot(cfg["assembly_id"])})
    if render_dir:
        render_dir.mkdir(parents=True)
        for name,scene in scenes.items():
            path = render_dir/f"{name}.png"
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True,scene=scene.name)
            result["renders"][name] = {"path":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
                                       "scene":scene.name,"camera":scene.camera.name,
                                       "resolution":[scene.render.resolution_x,scene.render.resolution_y],
                                       "samples":args.samples,"view_transform":scene.view_settings.view_transform,
                                       "look":scene.view_settings.look,"exposure":scene.view_settings.exposure}
    out.parent.mkdir(parents=True,exist_ok=True)
    report.parent.mkdir(parents=True,exist_ok=True)
    if source and hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
        raise RuntimeError("Source file changed during the operation.")
    result["candidate_sha256"] = save_candidate_exclusive(out)
    if source and hashlib.sha256(source.read_bytes()).hexdigest() != source_sha:
        raise RuntimeError("Source file changed during candidate publication.")
    result["source_preserved"] = True if source else "no source file loaded"
    with report.open("x") as stream:
        json.dump(result,stream,indent=2,sort_keys=True)
    print(json.dumps({"status":"executed","candidate":str(out),"report":str(report),
                      "object_count":result["object_count"],"renders":list(result["renders"])}))


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else [])
