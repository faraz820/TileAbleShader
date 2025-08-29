import bpy
import os

# ========= USER SETTINGS =========
# Folder that contains one subfolder per material (names must match Blender materials)
MATERIALS_ROOT = r"E:\video game art\HauntedGame\Textures"

# Work on selected objects only? If False, all mesh objects are processed.
SELECTED_ONLY = True

# UV placement parameters (for the 140x400 data texture)
U_FIXED   = 0.014286   # 2 / 140
V_START   = 0.995000   # 1 - 2/400
V_STEP    = 0.010000   # 4 / 400

# The UV map we write to is always the 3rd one (index 2)
TARGET_UV_INDEX = 2
RENAME_THIRD_UV = True
TARGET_UV_NAME  = "UV3_Data"
# =================================


def get_order_from_folder(root):
    """Return an alphabetically sorted list of subfolder names."""
    if not os.path.isdir(root):
        raise RuntimeError(f"Folder not found: {root}")
    names = [n for n in os.listdir(root) if os.path.isdir(os.path.join(root, n))]
    names.sort(key=str.casefold)
    return names


def make_material_to_uvpos_map(ordered_names, u_fixed, v_start, v_step):
    """Map material name (case-insensitive) -> (U, V) position."""
    mapping = {}
    for i, name in enumerate(ordered_names):
        v = v_start - i * v_step
        v = max(0.0, min(1.0, v))  # clamp just in case
        mapping[name.casefold()] = (u_fixed, v)
    return mapping


def ensure_third_uv(mesh):
    """Ensure the mesh has at least 3 UV layers and return the 3rd (index 2)."""
    uvs = mesh.uv_layers
    while len(uvs) < 3:
        uvs.new(name=f"UV{len(uvs)+1}")
    if RENAME_THIRD_UV:
        uvs[TARGET_UV_INDEX].name = TARGET_UV_NAME
    return uvs[TARGET_UV_INDEX]


def set_data_uv_for_object(obj, mat_to_uvpos):
    """Write constant UV per material into the 3rd UV map."""
    me = obj.data
    uv_layer = ensure_third_uv(me)
    uv_data = uv_layer.data

    # Material slot index -> (U,V)
    slot_index_to_pos = {}
    for idx, slot in enumerate(obj.material_slots):
        mat = slot.material
        if mat is None:
            continue
        key = mat.name.casefold()
        if key in mat_to_uvpos:
            slot_index_to_pos[idx] = mat_to_uvpos[key]

    missing = set()
    for poly in me.polygons:
        pos = slot_index_to_pos.get(poly.material_index)
        if pos is None:
            mat = (
                obj.material_slots[poly.material_index].material
                if obj.material_slots and poly.material_index < len(obj.material_slots)
                else None
            )
            if mat:
                missing.add(mat.name)
            continue
        # Collapse all loops of the polygon to a single UV point (scale to zero)
        for li in poly.loop_indices:
            uv_data[li].uv = pos

    if missing:
        print(f"[WARN] {obj.name}: materials not found in folder list -> {sorted(missing)}")


def main():
    ordered_names = get_order_from_folder(MATERIALS_ROOT)
    if not ordered_names:
        raise RuntimeError("No subfolders found in MATERIALS_ROOT.")
    print("Material order (from folder names):")
    for i, n in enumerate(ordered_names, 1):
        print(f"  {i:02d}: {n}")

    mat_to_uvpos = make_material_to_uvpos_map(ordered_names, U_FIXED, V_START, V_STEP)

    prev_mode = getattr(bpy.context, "mode", "OBJECT")
    if prev_mode != "OBJECT" and bpy.context.object:
        bpy.ops.object.mode_set(mode="OBJECT")

    targets = [o for o in (bpy.context.selected_objects if SELECTED_ONLY else bpy.data.objects) if o.type == 'MESH']
    if not targets:
        print("No mesh objects to process.")
        return

    for obj in targets:
        set_data_uv_for_object(obj, mat_to_uvpos)
        obj.data.update()

    if bpy.context.object and prev_mode != "OBJECT":
        try:
            bpy.ops.object.mode_set(mode=prev_mode)
        except Exception:
            pass

    print(f"Done. Wrote 3rd UV (index {TARGET_UV_INDEX}) on {len(targets)} mesh object(s). No active/render flags changed.")


if __name__ == "__main__":
    main()