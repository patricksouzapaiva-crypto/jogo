"""Cria um personagem completo (corpo MPFB + pose + cabelo + hanfu) numa cena Blender já aberta."""
import math, os, sys
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figurino


def criar(pos=(0, 0, 0), rot_z=0.0, genero=0.0, idade=0.45, cabelo="long01", pele="young_asian_female",
          cor_saia=(0.62, 0.05, 0.05), maos_juntas=True, cartoon=False):
    import addon_utils
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    from bl_ext.user_default.mpfb.services.humanservice import HumanService
    info = HumanService._create_default_human_info_dict()
    info["phenotype"].update({"gender": genero, "age": idade, "muscle": 0.4, "weight": 0.38, "proportions": 0.75,
                              "height": 0.6, "cupsize": 0.45, "firmness": 0.6,
                              "race": {"asian": 1.0, "caucasian": 0.0, "african": 0.0}})
    info.update({"eyes": "high-poly/high-poly.mhclo", "eyebrows": "eyebrow010/eyebrow010.mhclo",
                 "eyelashes": "eyelashes02/eyelashes02.mhclo", "hair": f"{cabelo}/{cabelo}.mhclo",
                 "teeth": "", "tongue": "", "rig": "default", "skin_mhmat": f"{pele}/{pele}.mhmat",
                 "skin_material_type": "ENHANCED_SSS", "eyes_material_type": "MAKESKIN", "alternative_materials": {}})
    corpo = HumanService.deserialize_from_dict(info, HumanService.get_default_deserialization_settings())
    rig = corpo.parent
    figurino.posar(rig, maos_juntas)
    figurino.cabelo_preto(corpo)
    figurino.hanfu(corpo, rig, cor=cor_saia)
    if cartoon:
        import rosto_cartoon
        rosto_cartoon.criar(rig, corpo)
    else:
        for o in figurino.coque(rig):                      # coque e grampo presos ao esqueleto
            o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    rig.location = pos; rig.rotation_euler = (0, 0, rot_z)
    bpy.context.view_layer.update()
    return rig, corpo
