bl_info = {
    "name": "Paste UV From Clipboard",
    "author": "You",
    "version": (1, 0, 0),
    "blender": (3, 0, 0),
    "location": "UV Editor > Search (F3)",
    "description": "Paste UV coordinates from clipboard to selected UV vertices",
    "category": "UV",
}

import bpy
import bmesh
import re

class UV_OT_paste_from_clipboard(bpy.types.Operator):
    bl_idname = "uv.paste_from_clipboard"
    bl_label = "Paste UV From Clipboard"
    bl_options = {'REGISTER', 'UNDO'}

    clamp_01: bpy.props.BoolProperty(
        name="Clamp 0..1",
        default=True,
        description="Clamp pasted coordinates into 0..1 range"
    )

    @staticmethod
    def parse_uv(text: str):
        nums = re.findall(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?', text)
        if len(nums) < 2:
            return None
        return float(nums[0]), float(nums[1])

    def execute(self, context):
        parsed = self.parse_uv(context.window_manager.clipboard)
        if not parsed:
            self.report({'ERROR'}, "Clipboard must contain two numbers (e.g. 0.014286, 0.750000)")
            return {'CANCELLED'}
        u, v = parsed
        if self.clamp_01:
            u = max(0.0, min(1.0, u))
            v = max(0.0, min(1.0, v))

        obj = context.edit_object
        if not obj or obj.type != 'MESH' or obj.mode != 'EDIT':
            self.report({'ERROR'}, "Go to Edit Mode with a mesh and select UV vertex/vertices.")
            return {'CANCELLED'}

        me = obj.data
        bm = bmesh.from_edit_mesh(me)
        uv_layer = bm.loops.layers.uv.verify()

        sel_loops = []
        use_sync = context.scene.tool_settings.use_uv_select_sync

        for f in bm.faces:
            if use_sync and not f.select:
                continue
            for l in f.loops:
                luv = l[uv_layer]
                if luv.select or (use_sync and l.vert.select):
                    sel_loops.append(l)

        if not sel_loops:
            self.report({'WARNING'}, "No UV vertices selected.")
            return {'CANCELLED'}

        for l in sel_loops:
            l[uv_layer].uv = (u, v)

        bmesh.update_edit_mesh(me, loop_triangles=False)
        return {'FINISHED'}

def register():
    bpy.utils.register_class(UV_OT_paste_from_clipboard)

def unregister():
    bpy.utils.unregister_class(UV_OT_paste_from_clipboard)

if __name__ == "__main__":
    register()



# Install and use
# Blender > Edit > Preferences > Add-ons > Install… > pick the .py > enable it.
# In the UV Editor, select the UV vertex (or vertices) you want to set.
# Copy from your web UI label (e.g., “Floor (0.014286, 0.750000)”).
# Press F3 and run “Paste UV From Clipboard”.
# Optional: Add a hotkey (Edit > Preferences > Keymap > Image Editor > UV Editor > Add New > assign Ctrl+Alt+V to uv.paste_from_clipboard), or add it to Quick Favorites (Q).