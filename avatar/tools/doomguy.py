"""lillwasa's Doomguy (RS_Avatar models/avatars/lillwasa_doomguy) as the baker wants a body: his bones under the Valve biped's names, the joints he has none of
(neck, eye) added, his three pictures as one (body left, head and visor right)."""
import os
import numpy as np
from PIL import Image
from srcmdl import read_mdl, read_vvd, read_vtx, read_vtf, read_bones
P = 'ValveBiped.Bip01_'
NAME = {'pelvis': 'Pelvis', 'chest': 'Spine4', 'head': 'Head1', 'Bone08': 'R_Clavicle', 'rarm1': 'R_UpperArm', 'rarm2': 'R_Forearm', 'Bone04': 'L_Clavicle', 'larm1': 'L_UpperArm', 'larm2': 'L_Forearm',
        'rleg1': 'R_Thigh', 'rleg2': 'R_Calf', 'rfoot': 'R_Foot', 'lleg1': 'L_Thigh', 'lleg2': 'L_Calf', 'lfoot': 'L_Foot'}
MADE = {P + 'Neck1': (0, 1.8, 64.0), 'ValveBiped.forward': (0, -3.4, 68.2), 'ValveBiped.Anim_Attachment_RH': (-26, 2, 46), 'ValveBiped.Anim_Attachment_LH': (26, 2, 46)}
def body(src):
    M = os.path.join(src, 'models/avatars/lillwasa_doomguy/doomguy'); T = os.path.join(src, 'materials/models/Doomguy/LiandriTrooper%s.vtf')
    mdl, vv, bones = read_mdl(M + '.mdl'), read_vvd(M + '.vvd'), read_bones(M + '.mdl')
    for b in bones: b['name'] = P + NAME[b['name']] if b['name'] in NAME else b['name']
    for n, at in MADE.items():
        w = np.eye(4); w[:3, 3] = at; bones.append(dict(name=n, world=w, parent=0))
    A = Image.new('RGB', (2048, 1024), (22, 23, 29)); at = {0: (0, 0, 1024), 1: (1024, 0, 512), 2: (1536, 0, 256)}     # what is left over is the colour of his gloves: the wrist in the sleeve wears it
    for k, n in enumerate(('BodyGreen', 'Head', 'Visor')): A.paste(read_vtf(T % n)[0].convert('RGB'), at[k][:2])
    uv = vv['uv'].astype(float).copy(); tr = []
    for m, t in read_vtx(M + '.dx90.vtx', mdl):
        x, y, z = at[m]; u = np.unique(t); uv[u] = (uv[u] * z + (x, y)) / (2048, 1024); tr.append(t)
    return vv['pos'].astype(float), vv['nrm'].astype(float), uv, np.concatenate(tr), bones, vv, A
