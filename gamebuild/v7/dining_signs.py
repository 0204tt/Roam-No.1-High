"""Remove the two exterior enamel plaques and their raised lettering only.
The brick fascias, individual transoms, doors, awnings and stairs stay in place.
"""
import bpy

def clear_dining_signs():
    objects = bpy.data.objects
    for title in ('西餐厅', '北餐厅'):
        plaque = objects[title+' · 入口铭牌与压条']
        lettering = objects[title]
        assert plaque.type == lettering.type == 'MESH'
        assert (plaque.location - lettering.location).length < .4
        for obj in (plaque, lettering):
            mesh = obj.data
            objects.remove(obj, do_unlink=True)
            if mesh.users == 0:
                bpy.data.meshes.remove(mesh)
        print('Cleared exterior plaque and lettering:', title)

clear_dining_signs()
