#!/usr/bin/env python3
"""Faz os veiculos leves do transito: utilitario (Vale 180 simplificado), carrinha comercial e roda. Uma so superficie por malha.
A cor vem nos vertices e o canal alfa diz o que e: 1 normal, .85 pintura, .70 farol, .55 farolim, .40 pisca, .25 vidro.   Uso: build_traffic.py saida.glb"""
import bpy, sys, math, os
import numpy as np
from mathutils import Matrix, Vector
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sai = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=R + '/jogo/carros/vale180/vale180.glb'); O = bpy.data.objects; COL = bpy.context.scene.collection
C = {'pintura': (1, 1, 1, .85), 'vidro': (.012, .015, .018, .25), 'farol': (.35, .37, .4, .25), 'luz_dia': (.7, .75, .8, .70), 'luz_medios': (.7, .75, .8, .70), 'luz_presenca': (.30, .01, .01, .55), 'luz_travao': (.35, .01, .01, .55), 'luz_pisca_dir': (.5, .18, .02, .40), 'luz_pisca_esq': (.5, .18, .02, .40), 'cromado': (.55, .56, .58, 1), 'matricula': (.6, .6, .58, 1), 'jante': (.42, .43, .45, 1), 'jante_escura': (.10, .10, .11, 1), 'pneu': (.022, .022, .023, 1), 'luz_marcha_atras': (.5, .5, .5, 1)}
M = bpy.data.materials.new('transito'); M.use_backface_culling = True
def pintar(o):
    me = o.data; a = me.color_attributes.new('Cor', 'FLOAT_COLOR', 'CORNER'); nomes = [(m.name.split('.')[0] if m else '') for m in me.materials]
    for p in me.polygons:
        c = C.get(nomes[p.material_index], (.02, .02, .022, 1))
        for i in p.loop_indices: a.data[i].color = c
    me.materials.clear(); me.materials.append(M); me.color_attributes.active_color = a
def simplificar(o, tri):
    n = sum(len(p.vertices) - 2 for p in o.data.polygons); bpy.context.view_layer.objects.active = o
    w = o.modifiers.new('w', 'WELD'); w.merge_threshold = .0008; d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tri / n); d.delimit = {'MATERIAL'}
    o.select_set(True); bpy.ops.object.modifier_apply(modifier='w'); bpy.ops.object.modifier_apply(modifier='d'); o.data.update(); print(o.name, n, '->', sum(len(p.vertices) - 2 for p in o.data.polygons))
def solto(o, nome):
    me = o.data.copy(); me.transform(o.matrix_world); q = O.new(nome, me); COL.objects.link(q); return q
def limpar_normais(o, ang=38):
    if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
    for p in o.data.polygons: p.use_smooth = True
    o.data.set_sharp_from_angle(angle=math.radians(ang))
util = solto(O['exterior'], 'utilitario'); roda = solto(O['roda_malha'], 'roda')
c = O['roda_malha'].matrix_world.translation; roda.data.transform(Matrix.Translation(-c))
simplificar(util, 6500); simplificar(roda, 420)
for o in (util, roda): limpar_normais(o); pintar(o)
# ---- carrinha comercial: seccoes ao longo do comprimento
def carrinha():
    E = [(2.48, .62, .80), (2.44, .93, .90), (2.2, 1.04, .955), (1.98, 1.08, .97), (1.60, 1.14, .975), (1.52, 1.20, .975), (.86, 1.93, .975), (.60, 1.99, .975), (-.02, 2.02, .975), (-1.19, 2.02, .975), (-1.60, 2.02, .975), (-2.01, 2.02, .975), (-2.42, 2.0, .965), (-2.50, 1.94, .93)]
    fr = [0, .17, .34, .50, .62, .90, .975]; lx = [.97, 1, 1, .995, .985, .925, .86]; v = []; f = []; mt = []; nomes = ['pintura', 'vidro', 'preto', 'luz_medios', 'luz_travao', 'pneu', 'luz_pisca_dir', 'matricula']
    for y, h, w in E:
        lin = [(w * lx[j], .30 + fr[j] * (h - .30)) for j in range(7)] + [(w * .60, h - .005), (w * .3, h + .008), (0, h + .012)]
        lin = lin + [(-x, z) for x, z in lin[-2::-1]]; v += [(x, y, z) for x, z in lin]
    m = 19
    for i in range(len(E) - 1):
        y0, y1 = E[i][0], E[i + 1][0]; ym = (y0 + y1) / 2
        for j in range(m - 1):
            a = i * m + j; f.append((a, a + 1, a + m + 1, a + m)); k = min(j, m - 2 - j); n = 'pintura'
            if k == 0: n = 'preto'
            if k == 1 and (abs(ym - 1.79) < .45 or abs(ym + 1.6) < .43): n = 'preto'
            if i == 5 and k >= 6: n = 'vidro'
            if k == 4 and i in (6, 7): n = 'vidro'
            if i == 1 and k in (4, 5): n = 'luz_medios'
            mt.append(nomes.index(n))
    for i, inv in ((0, False), (len(E) - 1, True)):
        b = i * m
        for j in range(9):
            q = (b + j, b + j + 1, b + 17 - j, b + 18 - j); f.append(q if inv else q[::-1]); n = 'pintura'
            if j in (0, 1): n = 'preto'
            if inv and j in (4,): n = 'vidro'
            mt.append(nomes.index(n))
    # farolins e farois como placas
    def placa(x, y, z, l, h, s, n):
        b = len(v); v.extend([(x - l / 2, y, z - h / 2), (x + l / 2, y, z - h / 2), (x + l / 2, y, z + h / 2), (x - l / 2, y, z + h / 2)]); f.append((b, b + 1, b + 2, b + 3) if s < 0 else (b + 3, b + 2, b + 1, b)); mt.append(nomes.index(n))
    for x in (-.80, .80): placa(x, -2.512, 1.15, .15, .42, -1, 'luz_travao'); placa(x, -2.512, 1.45, .15, .14, -1, 'luz_pisca_dir'); placa(x * .78, 2.492, .66, .30, .12, 1, 'luz_medios')
    placa(0, -2.513, .62, .5, .11, -1, 'matricula'); placa(0, 2.493, .48, .5, .11, 1, 'matricula'); placa(0, -2.511, 1.0, .02, 1.3, -1, 'preto')
    me = bpy.data.meshes.new('carrinha'); me.from_pydata([Vector(p) for p in v], [], f)
    for n in nomes: me.materials.append(bpy.data.materials.new(n + '.c'))
    for p, k in zip(me.polygons, mt): p.material_index = k
    o = O.new('carrinha', me); COL.objects.link(o); limpar_normais(o, 32); pintar(o); return o
van = carrinha()
import bmesh; b = bmesh.new(); b.from_mesh(van.data); cen = Vector((0, 0, 1)); fora = sum((1 if p.normal.dot(p.calc_center_median() - cen) > 0 else -1) for p in b.faces); print('normais para fora', fora, len(b.faces)); b.free()
for o in list(O):
    if o not in (util, roda, van): O.remove(o)
for o, n in ((util, 'utilitario'), (roda, 'roda'), (van, 'carrinha')): o.name = n; o.data.name = n; print(n, 'corrigido' if o.data.validate(clean_customdata=False) else 'valido')
bpy.ops.export_scene.gltf(filepath=sai, export_format='GLB', export_yup=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_materials='EXPORT', export_apply=True, export_texcoords=False); print(os.path.getsize(sai))
