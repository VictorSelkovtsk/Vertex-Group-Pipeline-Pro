bl_info = {
    "name": "Vertex Group Pipeline Tools",
    "author": "VictorSelkovtsk",
    "version": (2, 2),
    "blender": (2, 79, 0),
    "location": "Properties > Object Data",
    "description": "Find Subs + Lock + Merge (Weight Paint Ready)",
    "category": "Object",
}

import bpy


# -----------------------------
# UTIL
# -----------------------------
def get_children_recursive(bone):
    result = []
    for c in bone.children:
        result.append(c)
        result.extend(get_children_recursive(c))
    return result


def get_mesh_and_armature(context):
    ob = context.active_object

    if not ob:
        return None, None

    if ob.type == 'MESH':
        return ob, ob.find_armature()

    if ob.type == 'ARMATURE':
        for obj in context.scene.objects:
            if obj.type == 'MESH' and obj.find_armature() == ob:
                return obj, ob

    return None, None


# -----------------------------
# FIND SUBS + LOCK
# -----------------------------
class OBJECT_OT_find_subs_and_lock(bpy.types.Operator):
    bl_idname = "object.find_subs_and_lock"
    bl_label = "Find Subs (Lock)"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        mesh, arm = get_mesh_and_armature(context)

        if not mesh or not arm:
            self.report({'ERROR'}, "Mesh ou Armature não encontrados")
            return {'CANCELLED'}

        selected = [pb for pb in arm.pose.bones if pb.bone.select]

        if not selected:
            self.report({'ERROR'}, "Selecione pelo menos 1 bone")
            return {'CANCELLED'}

        all_bones = []

        for pb in selected:
            all_bones.append(pb.bone)
            all_bones.extend(get_children_recursive(pb.bone))

        bone_names = [b.name for b in all_bones]

        count = 0
        for vg in mesh.vertex_groups:
            if vg.name in bone_names:
                vg.lock_weight = True
                count += 1

        self.report({'INFO'}, "{} grupos bloqueados".format(count))
        return {'FINISHED'}


# -----------------------------
# LOCK APENAS SELECIONADOS
# -----------------------------
class OBJECT_OT_lock_selected_bones_only(bpy.types.Operator):
    bl_idname = "object.lock_selected_bones_only"
    bl_label = "Lock Selected Bones Only"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):

        mesh, arm = get_mesh_and_armature(context)

        if not mesh or not arm:
            self.report({'ERROR'}, "Mesh ou Armature não encontrados")
            return {'CANCELLED'}

        selected = [pb for pb in arm.pose.bones if pb.bone.select]

        if not selected:
            self.report({'ERROR'}, "Selecione pelo menos 1 bone")
            return {'CANCELLED'}

        bone_names = [pb.name for pb in selected]

        count = 0
        for vg in mesh.vertex_groups:
            if vg.name in bone_names:
                vg.lock_weight = True
                count += 1

        self.report({'INFO'}, "{} grupos bloqueados (somente selecionados)".format(count))
        return {'FINISHED'}


# -----------------------------
# MERGE LOCKED
# -----------------------------
class OBJECT_OT_merge_locked_vgroups(bpy.types.Operator):
    bl_idname = "object.merge_locked_vgroups"
    bl_label = "Merge Locked Vertex Groups"
    bl_options = {'REGISTER', 'UNDO'}

    delete_original = bpy.props.BoolProperty(
        name="Delete Originals",
        default=False
    )

    def execute(self, context):

        mesh, arm = get_mesh_and_armature(context)

        if not mesh:
            self.report({'ERROR'}, "Mesh não encontrado")
            return {'CANCELLED'}

        locked = [vg for vg in mesh.vertex_groups if vg.lock_weight]

        if len(locked) < 2:
            self.report({'ERROR'}, "Bloqueie pelo menos 2 grupos")
            return {'CANCELLED'}

        combined_name = "Merged_" + locked[0].name

        if combined_name in mesh.vertex_groups:
            combined = mesh.vertex_groups[combined_name]
        else:
            combined = mesh.vertex_groups.new(name=combined_name)

        for vg in locked:
            for v in mesh.data.vertices:
                for g in v.groups:
                    if g.group == vg.index:
                        combined.add([v.index], g.weight, 'ADD')

        if self.delete_original:
            for vg in locked:
                mesh.vertex_groups.remove(vg)
        else:
            for vg in locked:
                vg.lock_weight = False

        self.report({'INFO'}, "Merge concluído!")
        return {'FINISHED'}

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "delete_original")


# -----------------------------
# UI
# -----------------------------
class OBJECT_PT_vgroup_pipeline(bpy.types.Panel):
    bl_label = "Vertex Group Pipeline"
    bl_idname = "OBJECT_PT_vgroup_pipeline"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "data"

    def draw(self, context):
        layout = self.layout

        layout.label("Lock Methods:")
        layout.operator("object.find_subs_and_lock")
        layout.operator("object.lock_selected_bones_only")

        layout.separator()

        layout.label("Merge:")
        layout.operator("object.merge_locked_vgroups")


# -----------------------------
# REGISTER
# -----------------------------
def register():
    bpy.utils.register_class(OBJECT_OT_find_subs_and_lock)
    bpy.utils.register_class(OBJECT_OT_lock_selected_bones_only)
    bpy.utils.register_class(OBJECT_OT_merge_locked_vgroups)
    bpy.utils.register_class(OBJECT_PT_vgroup_pipeline)


def unregister():
    bpy.utils.unregister_class(OBJECT_OT_find_subs_and_lock)
    bpy.utils.unregister_class(OBJECT_OT_lock_selected_bones_only)
    bpy.utils.unregister_class(OBJECT_OT_merge_locked_vgroups)
    bpy.utils.unregister_class(OBJECT_PT_vgroup_pipeline)


if __name__ == "__main__":
    register()