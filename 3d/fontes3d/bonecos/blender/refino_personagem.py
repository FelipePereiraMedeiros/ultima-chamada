# ======================================================================
#  REFINO DE PERSONAGEM  -  Blender 4.2 a 5.x
#  Importe o .glb, abra a aba Scripting, cole e clique em Run (Alt+P).
#  Tambem importa sozinho se ARQUIVO apontar para o .glb.
# ======================================================================
import bpy, bmesh, math, os, traceback
from mathutils import Vector, kdtree

ARQUIVO   = globals().get("ARQUIVO", "")      # caminho do .glb; vazio = usa o que ja esta na cena
SAIDA     = globals().get("SAIDA", "")        # pasta dos renders; vazio = pasta do .blend ou temporaria
ETAPAS    = globals().get("ETAPAS", (1, 2, 3, 4))
RENDER    = globals().get("RENDER", (2, 4))   # renderiza depois destas etapas
QUADROS   = globals().get("QUADROS", 60)      # duracao da simulacao de pano
AMOSTRAS  = globals().get("AMOSTRAS", 128)
LADO      = globals().get("LADO", 1400)       # altura do render em pixels
DENSIDADE = globals().get("DENSIDADE", 1.0)   # 1 = final; 2 = rascunho, voxels duas vezes maiores

LOG = []
def diz(*a):
    t = " ".join(str(x) for x in a); LOG.append(t); print("[refino]", t)

def tenta(nome, f, *a, **k):
    """roda um passo; se falhar, avisa e segue com o resto"""
    try: return f(*a, **k)
    except Exception as e:
        diz("FALHOU", nome, "->", e); traceback.print_exc(); return None

def malhas(): return [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.get("estudio") and not o.get("manequim")]

def ativa(o):
    for x in bpy.context.selected_objects: x.select_set(False)
    o.hide_set(False); o.select_set(True); bpy.context.view_layer.objects.active = o

def mod(o, nome, tipo, **p):
    m = o.modifiers.new(nome, tipo)
    for k, v in p.items():
        try: setattr(m, k, v)
        except Exception as e: diz("  opcao ignorada", tipo, k, e)
    return m

def aplica(o, m):
    ativa(o); bpy.ops.object.modifier_apply(modifier=m.name)

# ---------------------------------------------------------------- classificacao
CORPO  = ("corpo", "pele", "skin", "body", "head", "cabeca", "arm", "leg", "hand", "foot", "torso")
SOLTAS = ("solta", "capa", "cape", "cloak", "saia", "skirt", "fita", "ribbon", "longo", "veu", "veil")
CABELO = ("cabelo", "hair")
METAL  = ("acessorio", "metal", "gold", "joia", "botao", "ring", "buckle")
def tipo(o):
    if o.get("tipo"): return {"acessorio": "acessorio"}.get(o["tipo"], o["tipo"])
    n = o.name.lower()
    for lista, t in ((SOLTAS, "solta"), (CORPO, "corpo"), (CABELO, "cabelo"), (METAL, "acessorio")):
        if any(x in n for x in lista): return t
    return "roupa"

MATERIA = {"pele": "pele", "skin": "pele", "feltro": "feltro", "linho": "linho", "couro": "couro", "leather": "couro", "seda": "seda",
           "cabelo": "cabelo", "hair": "cabelo", "metal": "metal", "gold": "metal", "gema": "gema", "porcelana": "porcelana", "brasa": "brasa"}
def materia(o):
    if o.get("material"): return o["material"]
    n = (o.name + " " + " ".join(s.material.name for s in o.material_slots if s.material)).lower()
    for k, v in MATERIA.items():
        if k in n: return v
    return {"corpo": "pele", "acessorio": "metal", "cabelo": "cabelo"}.get(tipo(o), "feltro")

# ---------------------------------------------------------------- cor por vertice atraves do remesh
def le_cor(o):
    a = o.data.color_attributes.active_color or (o.data.color_attributes[0] if len(o.data.color_attributes) else None)
    n = len(o.data.vertices)
    if a and a.domain == "POINT":
        c = [0.0] * (4 * n); a.data.foreach_get("color", c); return [tuple(c[i*4:i*4+3]) for i in range(n)]
    if a:
        s = [[0, 0, 0, 0] for _ in range(n)]
        for l, d in zip(o.data.loops, a.data):
            q = s[l.vertex_index]; q[0] += d.color[0]; q[1] += d.color[1]; q[2] += d.color[2]; q[3] += 1
        return [(q[0]/max(q[3], 1), q[1]/max(q[3], 1), q[2]/max(q[3], 1)) for q in s]
    cor = (.6, .6, .6)
    for sl in o.material_slots:
        if sl.material and sl.material.node_tree:
            for nd in sl.material.node_tree.nodes:
                if nd.type == "BSDF_PRINCIPLED": cor = tuple(nd.inputs["Base Color"].default_value[:3])
    return [cor] * n

def guarda_cor(o):
    c = le_cor(o); t = kdtree.KDTree(len(c))
    for i, v in enumerate(o.data.vertices): t.insert(v.co, i)
    t.balance(); return t, c

def poe_cor(o, g):
    t, c = g; me = o.data
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    a = me.color_attributes.new("Cor", "FLOAT_COLOR", "POINT"); d = []
    for v in me.vertices:
        s = [0, 0, 0]; w = 0
        for _, i, r in t.find_n(v.co, 4):
            k = 1 / (r + 1e-5); w += k; s = [s[j] + c[i][j] * k for j in range(3)]
        d += [s[0]/w, s[1]/w, s[2]/w, 1]
    a.data.foreach_set("color", d); me.color_attributes.active_color = a

def limpa(o, dist=1e-5):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=dist)
    bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-7)
    soltos = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=soltos, context="VERTS")
    b.to_mesh(o.data); b.free()

def quads(o):
    b = bmesh.new(); b.from_mesh(o.data)
    bmesh.ops.join_triangles(b, faces=b.faces, cmp_seam=False, cmp_sharp=False, cmp_uvs=False, cmp_vcols=False, cmp_materials=False,
                             angle_face_threshold=math.radians(60), angle_shape_threshold=math.radians(60))
    b.to_mesh(o.data); b.free()

def suave(o, graus=40):
    ativa(o)
    for p in o.data.polygons: p.use_smooth = True
    try: bpy.ops.object.shade_auto_smooth(angle=math.radians(graus))           # 4.1 em diante
    except Exception:
        try: bpy.ops.object.shade_smooth_by_angle(angle=math.radians(graus))
        except Exception:
            if hasattr(o.data, "use_auto_smooth"): o.data.use_auto_smooth = True; o.data.auto_smooth_angle = math.radians(graus)

# ================================================================ ETAPA 1
#  voxel (m) por materia: mao e rosto pedem mais detalhe do que calca
VOXEL = {"pele": .0040, "couro": .0032, "feltro": .0040, "linho": .0035}
def etapa1():
    for o in malhas():
        if o.data.users > 1: o.data = o.data.copy()
        ativa(o)
        if o.parent: bpy.ops.object.parent_clear(type="CLEAR_KEEP_TRANSFORM")
        ativa(o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); limpa(o)
    # pes no chao, centro em x = y = 0
    P = [v.co for o in malhas() for v in o.data.vertices]
    base = min(p.z for p in P); C = [p for o in malhas() if tipo(o) == "corpo" for p in (v.co for v in o.data.vertices)] or P
    d = Vector((-(min(p.x for p in C) + max(p.x for p in C)) / 2, -(min(p.y for p in C) + max(p.y for p in C)) / 2, -base))
    bpy.context.scene["deslocamento"] = list(d)
    for o in malhas():
        for v in o.data.vertices: v.co += d
        o.location = (0, 0, 0); o.data.update()
    for o in malhas():
        t = tipo(o); m = materia(o); diz("etapa 1:", o.name, "|", t, "|", m, "|", len(o.data.polygons), "faces")
        tenta("refino de " + o.name, refina, o, t, m)

def refina(o, t, m):
    if t == "corpo":
        g = guarda_cor(o); fecha(o)
        r = mod(o, "Remesh", "REMESH", mode="VOXEL", voxel_size=VOXEL.get(m, .004) * DENSIDADE, use_smooth_shade=True); aplica(o, r)
        sm = mod(o, "Suaviza", "SMOOTH", factor=.5, iterations=3 if m in ("couro", "pele") else 14); aplica(o, sm)
        poe_cor(o, g); suave(o, 60)
    elif t == "solta":
        # pano de simulacao: folha unica em quads, densidade regular
        quads(o); o["pano"] = 1; suave(o, 80)
    elif t == "roupa":
        quads(o); mod(o, "Bisel", "BEVEL", width=.0012, segments=2, limit_method="ANGLE", angle_limit=math.radians(50), use_clamp_overlap=True)
        mod(o, "Subdivide", "SUBSURF", levels=1, render_levels=2); suave(o, 50)
    elif t == "cabelo":
        quads(o); mod(o, "Subdivide", "SUBSURF", levels=1, render_levels=1); suave(o, 60)
    else:
        quads(o)
        if m == "porcelana":
            sm = mod(o, "Suaviza", "SMOOTH", factor=.5, iterations=4); aplica(o, sm); suave(o, 50)
        elif len(o.data.polygons) < 60000: mod(o, "Subdivide", "SUBSURF", levels=1, render_levels=1); suave(o, 50)
        else: suave(o, 50)

def fecha(o):
    """o voxel so entende volume fechado: tampa os furos antes"""
    b = bmesh.new(); b.from_mesh(o.data); bordas = [e for e in b.edges if e.is_boundary]
    if bordas: bmesh.ops.holes_fill(b, edges=bordas, sides=0)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()

# ================================================================ ETAPA 2
class No:
    """atalho para montar nos sem repetir codigo"""
    def __init__(s, mt):
        mt.use_nodes = True; s.t = mt.node_tree; s.t.nodes.clear(); s.x = 0
        s.b = s.n("ShaderNodeBsdfPrincipled"); s.o = s.n("ShaderNodeOutputMaterial"); s.l(s.b.outputs[0], s.o.inputs[0])
        s.p = s.n("ShaderNodeTexCoord").outputs["Object"]
    def n(s, tp, **k):
        q = s.t.nodes.new(tp); q.location = (-220 * (s.x % 7), -260 * (s.x // 7)); s.x += 1
        for a, v in k.items(): setattr(q, a, v)
        return q
    def l(s, a, b): s.t.links.new(a, b)
    def set(s, **k):
        for a, v in k.items():
            for nome in (a.replace("_", " "), {"Subsurface_Weight": "Subsurface", "Sheen_Weight": "Sheen", "Coat_Weight": "Clearcoat"}.get(a, "")):
                if nome in s.b.inputs: s.b.inputs[nome].default_value = v; break
    def ruido(s, esc, det=4, rug=.55, vetor=None):
        q = s.n("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = esc; q.inputs["Detail"].default_value = det; q.inputs["Roughness"].default_value = rug; s.l(vetor or s.p, q.inputs["Vector"]); return q.outputs[0]
    def onda(s, esc, eixo, dist=1.0):
        q = s.n("ShaderNodeTexWave", bands_direction=eixo); q.inputs["Scale"].default_value = esc; q.inputs["Distortion"].default_value = dist; q.inputs["Detail"].default_value = 1; s.l(s.p, q.inputs["Vector"]); return q.outputs["Fac"] if "Fac" in q.outputs else q.outputs[1]
    def mat(s, op, a, b):
        q = s.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: s.l(v, q.inputs[i])
        return q.outputs[0]
    def rampa(s, f, *pts):
        q = s.n("ShaderNodeValToRGB"); e = q.color_ramp.elements
        while len(e) < len(pts): e.new(.5)
        for el, (p, v) in zip(e, pts): el.position = p; el.color = (v, v, v, 1) if isinstance(v, (int, float)) else (*v, 1)
        s.l(f, q.inputs[0]); return q.outputs[0]
    def relevo(s, h, dist, forca=1.0, antes=None):
        q = s.n("ShaderNodeBump"); q.inputs["Strength"].default_value = forca; q.inputs["Distance"].default_value = dist; s.l(h, q.inputs["Height"])
        if antes: s.l(antes, q.inputs["Normal"])
        return q.outputs[0]
    def vezes(s, a, b, f=1.0):
        q = s.n("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY"); q.inputs[0].default_value = f; s.l(a, q.inputs[6])
        if isinstance(b, tuple): q.inputs[7].default_value = (*b, 1)
        else: s.l(b, q.inputs[7])
        return q.outputs[2]
    def cor(s, fixa=None):
        """cor pintada, com sujeira nos vaos (Ambient Occlusion no proprio material, vale em Cycles e Eevee)"""
        if fixa: q = s.n("ShaderNodeRGB"); q.outputs[0].default_value = (*fixa, 1); c = q.outputs[0]
        else: q = s.n("ShaderNodeVertexColor", layer_name="Cor"); c = q.outputs[0]
        ao = s.n("ShaderNodeAmbientOcclusion", samples=8); ao.inputs["Distance"].default_value = .06; s.l(c, ao.inputs["Color"])
        return s.vezes(ao.outputs["Color"], s.rampa(ao.outputs["AO"], (.15, .30), (.75, 1.0)))

def material(m, fixa=None, nome=None):
    mt = bpy.data.materials.new(nome or "PBR_" + m); s = No(mt); c = s.cor(fixa); s.set(Metallic=0.0)
    if m == "pele":
        s.set(Subsurface_Weight=.18, Subsurface_Radius=(1, .35, .2), Subsurface_Scale=.012, Roughness=.48)
        poro = s.ruido(520, 3); mancha = s.ruido(26, 4); c = s.vezes(c, s.rampa(mancha, (.3, (.84, .74, .70)), (.7, (1.06, 1.0, .97))))
        s.l(s.rampa(mancha, (.3, .40), (.7, .60)), s.b.inputs["Roughness"]); s.l(s.relevo(poro, .0004, .5, s.relevo(mancha, .003, .25)), s.b.inputs["Normal"])
    elif m in ("feltro", "linho", "seda"):
        esc, d, rug, sheen = {"feltro": (150, .0007, .92, .55), "linho": (210, .0006, .88, .25), "seda": (420, .00022, .38, .5)}[m]
        # trama e urdume: duas ondas cruzadas, quebradas por ruido
        tr = s.mat("ADD", s.mat("MULTIPLY", s.onda(esc, "X", .8), .5), s.mat("MULTIPLY", s.onda(esc, "Z", .8), .5)); fio = s.ruido(900 if m != "feltro" else 420, 5); amassa = s.ruido(9 if m != "seda" else 14, 3)
        h = s.mat("ADD", tr if m != "feltro" else s.mat("MULTIPLY", tr, .45), s.mat("MULTIPLY", fio, .9 if m == "feltro" else .4))
        s.l(s.relevo(h, d, .75, s.relevo(amassa, .012 if m != "seda" else .006, .35)), s.b.inputs["Normal"])
        c = s.vezes(c, s.rampa(fio, (.30, .72), (.70, 1.12))); s.set(Roughness=rug, Sheen_Weight=sheen, Sheen_Roughness=.45 if m != "seda" else .3)
        if m == "seda": s.set(Anisotropic=.45); s.l(s.rampa(amassa, (.3, .30), (.7, .50)), s.b.inputs["Roughness"])
    elif m == "couro":
        v = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 210; s.l(s.p, v.inputs["Vector"]); g = s.rampa(v.outputs[0], (0, 0), (.12, 1)); dob = s.ruido(34, 5)
        s.l(s.relevo(g, .0005, .55, s.relevo(dob, .003, .4)), s.b.inputs["Normal"]); s.l(s.rampa(dob, (.32, .34), (.68, .66)), s.b.inputs["Roughness"]); c = s.vezes(c, s.rampa(dob, (.3, .70), (.72, 1.35))); s.set(Coat_Weight=.12, Coat_Roughness=.35)
    elif m == "metal":
        # riscos: ruido esticado num eixo; o ColorRamp separa polido de gasto
        mp = s.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (900, 60, 900); s.l(s.p, mp.inputs["Vector"]); risco = s.ruido(1.0, 6, .7, mp.outputs[0]); gasto = s.ruido(60, 6)
        s.set(Metallic=1.0); s.l(s.mat("ADD", s.rampa(risco, (.42, .10), (.62, .26)), s.rampa(gasto, (.40, .04), (.70, .28))), s.b.inputs["Roughness"]); s.l(s.relevo(risco, .00012, .5, s.relevo(gasto, .0008, .35)), s.b.inputs["Normal"]); c = s.vezes(c, s.rampa(gasto, (.35, 1.0), (.75, .55)))
    elif m == "cabelo":
        mp = s.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (420, 420, 30); s.l(s.p, mp.inputs["Vector"]); f = s.ruido(1.0, 5, .6, mp.outputs[0])
        s.l(s.relevo(f, .0016, .8), s.b.inputs["Normal"]); c = s.vezes(c, s.rampa(f, (.3, .45), (.7, 1.5))); s.set(Roughness=.42, Anisotropic=.6, Sheen_Weight=.2)
    elif m == "porcelana":
        v = s.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 13; w = s.n("ShaderNodeVectorMath", operation="ADD"); rn = s.n("ShaderNodeTexNoise"); rn.inputs["Scale"].default_value = 9; s.l(s.p, rn.inputs["Vector"]); esc = s.n("ShaderNodeVectorMath", operation="SCALE"); esc.inputs["Scale"].default_value = .10; s.l(rn.outputs[1], esc.inputs[0]); s.l(s.p, w.inputs[0]); s.l(esc.outputs[0], w.inputs[1]); s.l(w.outputs[0], v.inputs["Vector"])
        tr = s.rampa(v.outputs[0], (0, 0), (.007, 1)); mancha = s.ruido(18, 6); falha = s.rampa(mancha, (.46, 1), (.54, 0)); tr2 = s.mat("MAXIMUM", tr, falha)
        c = s.vezes(s.vezes(c, s.rampa(tr2, (0, (.22, .15, .10)), (1, 1.0))), s.rampa(mancha, (.35, (.86, .80, .70)), (.65, 1.0))); s.l(s.relevo(tr2, .0006, .5), s.b.inputs["Normal"]); s.set(Roughness=.24, Coat_Weight=.5, Coat_Roughness=.08, Subsurface_Weight=.08, Subsurface_Scale=.01)
    elif m == "gema": s.set(Roughness=.03, Transmission_Weight=.55, IOR=1.76, Coat_Weight=1.0)
    elif m == "brasa": s.set(Emission_Strength=9.0); s.l(c, s.b.inputs["Emission Color"])
    else: s.set(Roughness=.6)
    s.l(c, s.b.inputs["Base Color"]); return mt

def etapa2():
    feitos = {}
    for o in malhas():
        m = materia(o)
        if "Cor" not in o.data.color_attributes: tenta("cor de " + o.name, poe_cor, o, guarda_cor(o))
        mt = feitos.get(m) or tenta("material " + m, material, m)
        if not mt: continue
        feitos[m] = mt; o.data.materials.clear(); o.data.materials.append(mt)
        if o.get("forro"):
            c = tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in o["forro"]); o.data.materials.append(material("seda", c, "Forro_" + o.name))
        if tipo(o) == "solta" and not o.modifiers.get("Espessura"): veste_espessura(o)
    diz("etapa 2:", len(feitos), "materiais:", ", ".join(feitos))

def veste_espessura(o):
    e = o.get("espessura", .006); mod(o, "Espessura", "SOLIDIFY", thickness=e, offset=-1, material_offset=1 if o.get("forro") else 0, material_offset_rim=0, use_even_offset=False); mod(o, "Subdivide", "SUBSURF", levels=1, render_levels=1)

# ================================================================ ETAPA 3
PANO = {"seda":   dict(mass=.15, tension_stiffness=5,  compression_stiffness=5,  shear_stiffness=5,  bending_stiffness=.05, air_damping=1),
        "linho":  dict(mass=.3,  tension_stiffness=15, compression_stiffness=15, shear_stiffness=15, bending_stiffness=.5,  air_damping=1),
        "feltro": dict(mass=.4,  tension_stiffness=20, compression_stiffness=20, shear_stiffness=15, bending_stiffness=3.0, air_damping=2),
        "cabelo": dict(mass=.2,  tension_stiffness=40, compression_stiffness=40, shear_stiffness=30, bending_stiffness=8.0, air_damping=2)}
def etapa3():
    sc = bpy.context.scene
    for o in [x for x in bpy.data.objects if x.name.startswith("Manequim_")]: bpy.data.objects.remove(o)
    soltas = sorted([o for o in malhas() if tipo(o) == "solta" or (tipo(o) == "cabelo" and longo(o))], key=raio); corpo = [o for o in malhas() if tipo(o) == "corpo" and o not in soltas]
    for o in corpo: tenta("colisao em " + o.name, colide, o)
    # de dentro para fora. Duas folhas abertas se prendem uma na outra; por isso cada roupa de dentro ganha um manequim
    # fechado e invisivel, que so as roupas de fora enxergam (colecao propria de colisao)
    manequins = []
    for i, o in enumerate(soltas):
        c = bpy.data.collections.get("Colide_" + o.name) or bpy.data.collections.new("Colide_" + o.name)
        for x in corpo + manequins:
            if x.name not in c.objects: c.objects.link(x)
        tenta("pano em " + o.name, pano, o, GUIA if i < len(soltas) - 1 else 0, c)
        if i < len(soltas) - 1:
            q = tenta("manequim de " + o.name, manequim, o)
            if q: manequins.append(q)
    sc.frame_start = 1; sc.frame_end = QUADROS
    for q in range(1, QUADROS + 1): sc.frame_set(q)
    for o in soltas: tenta("conferir " + o.name, confere, o)

def manequim(o):
    b = bmesh.new(); b.from_mesh(o.data); r = bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.delete(b, geom=list({x for x in r["geom_interior"] + r["geom_unused"] if isinstance(x, bmesh.types.BMVert)}), context="VERTS")
    me = bpy.data.meshes.new("Manequim"); b.faces.ensure_lookup_table(); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
    q = bpy.data.objects.new("Manequim_" + o.name, me); q["manequim"] = 1; bpy.context.scene.collection.objects.link(q)
    r = mod(q, "Remesh", "REMESH", mode="VOXEL", voxel_size=.015); aplica(q, r); colide(q); q.hide_render = True; q.display_type = "WIRE"; return q

def longo(o): z = [v.co.z for v in o.data.vertices]; return max(z) - min(z) > .55
def raio(o): return sum(math.hypot(v.co.x, v.co.y) for v in o.data.vertices) / len(o.data.vertices)

def colide(o):
    if not o.modifiers.get("Collision"): ativa(o); bpy.ops.object.modifier_add(type="COLLISION")
    c = o.collision; c.thickness_outer = .005; c.thickness_inner = .01; c.cloth_friction = 12; c.damping = .4
GUIA = globals().get("GUIA", .22)
def pano(o, guia=0, colecao=None):
    """Pin_Fisica: 1 na linha presa, cai suave ate 0 para a dobra nascer sem quina"""
    me = o.data; z = [v.co.z for v in me.vertices]; topo, alt = max(z), max(z) - min(z); g = o.vertex_groups.get("Pin_Fisica") or o.vertex_groups.new(name="Pin_Fisica")
    preso = globals().get("PRESO", {}).get(o.name, .10 if tipo(o) == "solta" else .22); n = 0
    barra = bordas_verticais(o) if tipo(o) == "solta" else {}
    for v in me.vertices:
        q = (topo - v.co.z) / alt; w = 1.0 if q < preso else max(0.0, 1 - (q - preso) / .10); w = w * w * (3 - 2 * w)
        w = max(w, barra.get(v.index, 0) * BARRA, guia)
        if w > 0: g.add([v.index], w, "REPLACE"); n += 1
    m = mod(o, "Cloth", "CLOTH"); k = PANO.get("seda" if o.get("forro") is None and materia(o) == "seda" else materia(o), PANO["linho"]); s = m.settings
    for a, b in k.items():
        try: setattr(s, a, b)
        except Exception as e: diz("  opcao de pano ignorada", a, e)
    s.quality = 8; s.vertex_group_mass = "Pin_Fisica"; s.pin_stiffness = 1.0
    c = m.collision_settings; c.use_collision = True; c.collision_quality = 4; c.distance_min = .005; c.use_self_collision = True; c.self_distance_min = .004; c.self_friction = 5
    if colecao: c.collection = colecao
    m.point_cache.frame_start = 1; m.point_cache.frame_end = QUADROS
    # ordem: Cloth primeiro, espessura e subdivisao depois
    ativa(o); bpy.ops.object.modifier_move_to_index(modifier=m.name, index=0); diz("etapa 3:", o.name, "|", n, "de", len(me.vertices), "vertices no Pin_Fisica")

BARRA = globals().get("BARRA", .15)
def bordas_verticais(o):
    """bainha com peso: a borda aberta da frente fica levemente guiada, senao enrosca na mao e na casaca"""
    b = bmesh.new(); b.from_mesh(o.data); r = {}
    for e in b.edges:
        d = e.verts[1].co - e.verts[0].co
        if e.is_boundary and abs(d.z) > .7 * d.length:
            for v in e.verts: r[v.index] = 1.0
    anel = set(r)
    for k in (.7, .4, .2):
        prox = {x.index for i in anel for x in _viz(b, i)} - set(r)
        for i in prox: r[i] = k
        anel = prox
    b.free(); return r
def _viz(b, i):
    b.verts.ensure_lookup_table(); return [e.other_vert(b.verts[i]) for e in b.verts[i].link_edges]

def confere(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); me = e.to_mesh(); z = [v.co.z for v in me.vertices]; x = max(abs(v.co.x) for v in me.vertices)
    ruim = min(z) < -.25 or x > 2 or any(q != q for q in z); e.to_mesh_clear(); diz("  ", o.name, "assentou entre z =", round(min(z), 3), "e", round(max(z), 3), "| ATENCAO: explodiu ou caiu" if ruim else "| ok")

# ================================================================ ETAPA 4
def limpa_estudio():
    for o in list(bpy.data.objects):
        if o.get("estudio") or o.type in ("LIGHT", "CAMERA") or (o.type == "MESH" and o.name == "Cube" and len(o.data.vertices) == 8): bpy.data.objects.remove(o)

def estudio():
    limpa_estudio(); sc = bpy.context.scene; P = [v.co for o in malhas() for v in o.data.vertices]; H = max(p.z for p in P); alvo = Vector((0, 0, H * .52))
    # luzes e fundo giram com a camera: as costas recebem a mesma luz da frente
    giro = bpy.data.objects.new("Estudio", None); giro["estudio"] = 1; sc.collection.objects.link(giro)
    def luz(nome, pos, w, tam, cor):
        L = bpy.data.lights.new(nome, "AREA"); L.energy = w; L.shape = "RECTANGLE"; L.size = tam; L.size_y = tam * 1.6; L.color = cor; o = bpy.data.objects.new(nome, L); o.location = pos; o.rotation_euler = (alvo - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); o["estudio"] = 1; o.parent = giro; sc.collection.objects.link(o)
    luz("Key", (-2.1, -2.7, 2.9), 190, 1.1, (1, .90, .78)); luz("Fill", (2.9, -2.3, 1.5), 48, 2.4, (.72, .84, 1)); luz("Rim", (1.7, 2.6, 2.8), 260, .8, (.80, .88, 1)); luz("Rim_2", (-2.2, 2.1, 1.7), 90, .7, (1, .72, .52))
    # fundo infinito
    b = bmesh.new(); pf = [(-3.6, 0), (2.2, 0)] + [(2.2 + 1.4 * math.sin(a), 1.4 - 1.4 * math.cos(a)) for a in [math.pi / 2 * i / 12 for i in range(1, 13)]] + [(3.6, 5)]
    L = [[b.verts.new((x, y, z)) for y, z in pf] for x in (-7, 7)]
    for i in range(len(pf) - 1): b.faces.new((L[0][i], L[1][i], L[1][i+1], L[0][i+1])).smooth = True
    me = bpy.data.meshes.new("Fundo"); b.to_mesh(me); b.free(); f = bpy.data.objects.new("Fundo", me); f["estudio"] = 1; f.parent = giro; sc.collection.objects.link(f); mt = bpy.data.materials.new("Fundo"); mt.use_nodes = True; q = mt.node_tree.nodes["Principled BSDF"].inputs; q["Base Color"].default_value = (.045, .042, .050, 1); q["Roughness"].default_value = .75; me.materials.append(mt)
    w = sc.world or bpy.data.worlds.new("Estudio"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get("Background")
    if bg: bg.inputs[0].default_value = (.35, .42, .55, 1); bg.inputs[1].default_value = .12
    # gerenciamento de cor
    v = sc.view_settings
    try: v.view_transform = "AgX"; v.look = "AgX - Medium High Contrast"
    except Exception as e: diz("AgX indisponivel nesta versao:", e)
    v.exposure = globals().get("EXPOSICAO", 0.0)
    # Ambient Occlusion do motor (o nome mudou entre versoes); os materiais ja trazem o seu
    for alvo_, prop, val in ((getattr(sc, "eevee", None), "use_gtao", True), (getattr(sc, "eevee", None), "use_raytracing", True), (getattr(sc, "eevee", None), "use_fast_gi", True), (w.light_settings, "distance", .25)):
        if alvo_ is not None and hasattr(alvo_, prop):
            try: setattr(alvo_, prop, val)
            except Exception: pass
    c = bpy.data.cameras.new("Camera"); c.lens = 85; o = bpy.data.objects.new("Camera", c); o["estudio"] = 1; sc.collection.objects.link(o); sc.camera = o; return H

def mira(ang, alt, dist, y):
    o = bpy.context.scene.camera; a = math.radians(ang); bpy.data.objects["Estudio"].rotation_euler[2] = math.radians(ang - 28); o.location = (math.sin(a) * dist, -math.cos(a) * dist, alt); o.rotation_euler = (Vector((0, 0, y)) - o.location).to_track_quat("-Z", "Y").to_euler()

def motor():
    sc = bpy.context.scene; r = sc.render
    try:
        r.engine = "CYCLES"; cy = sc.cycles; cy.samples = AMOSTRAS; cy.use_denoising = True; cy.use_adaptive_sampling = True; cy.max_bounces = 6; cy.device = "CPU"
        try:
            p = bpy.context.preferences.addons["cycles"].preferences
            for t in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
                try: p.compute_device_type = t; p.get_devices()
                except Exception: continue
                g = [d for d in p.devices if d.type == t]
                if g:
                    for d in p.devices: d.use = d.type == t
                    cy.device = "GPU"; diz("Cycles na placa:", g[0].name); break
        except Exception as e: diz("Cycles no processador:", e)
    except Exception as e: diz("Cycles indisponivel, fica o Eevee:", e)
    r.resolution_x = int(LADO * .62); r.resolution_y = LADO; r.resolution_percentage = 100; r.image_settings.file_format = "PNG"

def pasta(): p = SAIDA or (os.path.dirname(bpy.data.filepath) if bpy.data.filepath else bpy.app.tempdir); os.makedirs(p, exist_ok=True); return p

def foto(rotulo, vistas=None):
    H = estudio(); motor(); sc = bpy.context.scene; saiu = []
    for nome, (ang, alt, dist, y) in (vistas or {"corpo": (28, H * .62, H * 3.15, H * .50), "costas": (205, H * .62, H * 3.15, H * .50), "rosto": (22, H * .90, H * 1.45, H * .80)}).items():
        mira(ang, alt, dist, y); sc.render.filepath = os.path.join(pasta(), "%s_%s.png" % (rotulo, nome)); bpy.ops.render.render(write_still=True); saiu.append(sc.render.filepath)
    diz("render:", *saiu); return saiu

def etapa4():
    H = estudio(); motor(); mira(28, H * .62, H * 3.15, H * .50); diz("etapa 4: luzes Key, Fill e Rim, AO, AgX e camera prontas")

# ================================================================ EXECUCAO
def principal():
    if bpy.context.object and bpy.context.object.mode != "OBJECT": bpy.ops.object.mode_set(mode="OBJECT")
    if ARQUIVO:
        limpa_estudio(); (bpy.ops.import_scene.gltf if ARQUIVO.lower().endswith((".glb", ".gltf")) else bpy.ops.wm.obj_import)(filepath=ARQUIVO)
    if not malhas(): diz("nenhuma malha na cena: importe o .glb antes de rodar"); return
    for i, f in ((1, etapa1), (2, etapa2), (3, etapa3), (4, etapa4)):
        if i in ETAPAS: tenta("etapa %d" % i, f)
        if i in RENDER and i in ETAPAS: tenta("render da etapa %d" % i, foto, "etapa%d" % i)
    diz("fim:", len(malhas()), "pecas |", sum(1 for x in LOG if x.startswith("FALHOU")), "falhas")
principal()
