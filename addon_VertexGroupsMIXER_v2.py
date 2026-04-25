bl_info = {
    "name": "Vertex Group Pipeline Pro",
    "author": "VictorSelkovtsk",
    "version": (4, 0),
    "blender": (3, 6, 0),
    "location": "Properties > Object Data",
    "description": "Advanced Vertex Group Tools (Lock, Filter, Merge, Normalize)",
    "category": "Object",
}

import bpy


# -----------------------------
# UTIL
# -----------------------------
def get_meshes(context):
    return [obj for obj in context.selected_objects if obj.type == 'MESH']


def get_armature(mesh):
    return mesh.find_armature()


def get_selected_bones(arm):
    return [pb for pb in arm.pose.bones if pb.bone.select] if arm else []


def get_children_recursive(bone):
    result = []
    for c in bone.children:
        result.append(c)
        result.extend(get_children_recursive(c))
    return result


# -----------------------------
# SETTINGS
# -----------------------------
class VGP_Settings(bpy.types.PropertyGroup):
    name_filter: bpy.props.StringProperty(
        name="Filter",
        description="Filtrar grupos por nome",
        default=""
    )

    normalize: bpy.props.BoolProperty(
        name="Normalize",
        default=False
    )

    delete_original: bpy.props.BoolProperty(
        name="Delete Originals",
        default=False
    )


# -----------------------------
# LOCK
# -----------------------------
class VGP_OT_lock(bpy.types.Operator):
    bl_idname = "vgp.lock"
    bl_label = "Lock by Bones"
    bl_options = {'REGISTER', 'UNDO'}

    include_children: bpy.props.BoolProperty(default=True)

    def execute(self, context):
        meshes = get_meshes(context)

        if not meshes:
            self.report({'ERROR'}, "Selecione pelo menos 1 mesh")
            return {'CANCELLED'}

        total = 0

        for mesh in meshes:
            arm = get_armature(mesh)
            bones = get_selected_bones(arm)

            if not bones:
                continue

            bone_names = []

            for pb in bones:
                bone_names.append(pb.name)
                if self.include_children:
                    bone_names += [b.name for b in get_children_recursive(pb.bone)]

            for vg in mesh.vertex_groups:
                if vg.name in bone_names:
                    vg.lock_weight = True
                    total += 1

        self.report({'INFO'}, f"{total} grupos bloqueados")
        return {'FINISHED'}


# -----------------------------
# PREVIEW
# -----------------------------
class VGP_OT_preview(bpy.types.Operator):
    bl_idname = "vgp.preview"
    bl_label = "Preview Locked Groups"

    def execute(self, context):
        meshes = get_meshes(context)
        msg = []

        for m in meshes:
            locked = [vg.name for vg in m.vertex_groups if vg.lock_weight]
            msg.append(f"{m.name}: {len(locked)} grupos")

        self.report({'INFO'}, " | ".join(msg))
        return {'FINISHED'}


# -----------------------------
# MERGE
# -----------------------------
class VGP_OT_merge(bpy.types.Operator):
    bl_idname = "vgp.merge"
    bl_label = "Merge Locked Groups"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        settings = context.scene.vgp_settings
        meshes = get_meshes(context)

        if not meshes:
            self.report({'ERROR'}, "Nenhuma mesh selecionada")
            return {'CANCELLED'}

        for mesh in meshes:

            locked = [vg for vg in mesh.vertex_groups if vg.lock_weight]

            if len(locked) < 2:
                continue

            new_name = "Merged_" + locked[0].name
            new_vg = mesh.vertex_groups.get(new_name) or mesh.vertex_groups.new(name=new_name)

            for v in mesh.data.vertices:
                total_weight = 0

                for g in v.groups:
                    vg = mesh.vertex_groups[g.group]
                    if vg in locked:
                        total_weight += g.weight

                if total_weight > 0:
                    new_vg.add([v.index], total_weight, 'REPLACE')

            if settings.normalize:
                bpy.context.view_layer.objects.active = mesh
                bpy.ops.object.vertex_group_normalize_all()

            if settings.delete_original:
                for vg in locked:
                    mesh.vertex_groups.remove(vg)
            else:
                for vg in locked:
                    vg.lock_weight = False

        self.report({'INFO'}, "Merge finalizado")
        return {'FINISHED'}


# -----------------------------
# CLEAN
# -----------------------------
class VGP_OT_clean(bpy.types.Operator):
    bl_idname = "vgp.clean"
    bl_label = "Unlock All"
    bl_options = {'REGISTER', 'UNDO'}

    def execute(self, context):
        for mesh in get_meshes(context):
            for vg in mesh.vertex_groups:
                vg.lock_weight = False

        self.report({'INFO'}, "Todos desbloqueados")
        return {'FINISHED'}


# -----------------------------
# UI
# -----------------------------
class VGP_PT_panel(bpy.types.Panel):
    bl_label = "Vertex Pipeline Pro"
    bl_idname = "VGP_PT_panel"
    bl_space_type = 'PROPERTIES'
    bl_region_type = 'WINDOW'
    bl_context = "data"

    def draw(self, context):
        layout = self.layout
        s = context.scene.vgp_settings

        col = layout.column()
        col.label(text="Lock")
        col.operator("vgp.lock")

        layout.separator()

        col = layout.column()
        col.label(text="Preview")
        col.operator("vgp.preview")

        layout.separator()

        col = layout.column()
        col.label(text="Merge")
        col.prop(s, "normalize")
        col.prop(s, "delete_original")
        col.operator("vgp.merge")

        layout.separator()
        layout.operator("vgp.clean")


# -----------------------------
# REGISTER
# -----------------------------
classes = (
    VGP_Settings,
    VGP_OT_lock,
    VGP_OT_preview,
    VGP_OT_merge,
    VGP_OT_clean,
    VGP_PT_panel,
)


def register():
    for c in classes:
        bpy.utils.register_class(c)
    bpy.types.Scene.vgp_settings = bpy.props.PointerProperty(type=VGP_Settings)


def unregister():
    for c in reversed(classes):
        bpy.utils.unregister_class(c)
    del bpy.types.Scene.vgp_settings


if __name__ == "__main__":
    register()