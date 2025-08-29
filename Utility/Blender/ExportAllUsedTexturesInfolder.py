import bpy
import os
import shutil
from pathlib import Path

# =============== CONFIG =================
# Output directory (can be relative to .blend with //)
OUTPUT_DIR = "E:\\video game art\\HauntedGame\\Textures"

# Put textures into subfolders named after the material
PER_MATERIAL_SUBFOLDERS = True

# If saving into one folder, prefix filenames with material name to avoid collisions
PREFIX_FILENAMES_WITH_MATERIAL = True

# Only export textures used by materials on selected objects
ONLY_SELECTED_OBJECTS = True

# Overwrite existing files at destination
OVERWRITE = False

# Default format for saving packed/generated images
DEFAULT_SAVE_EXTENSION = ".png"  # will save via image.save_render as PNG
# =======================================


def safe_name(name: str) -> str:
    s = "".join(c if c.isalnum() or c in " ._-" else "_" for c in str(name))
    s = s.strip().strip(".")
    return s or "untitled"


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def abspath(p: str) -> str:
    return bpy.path.abspath(p) if p else ""


def copy_file(src: str, dst: str):
    ensure_dir(Path(dst).parent)
    shutil.copy2(src, dst)


def iter_images_in_node_tree(node_tree, visited=None):
    if not node_tree:
        return
    if visited is None:
        visited = set()
    if node_tree in visited:
        return
    visited.add(node_tree)

    for node in node_tree.nodes:
        # Image Texture nodes
        if getattr(node, "type", "") == 'TEX_IMAGE' and getattr(node, "image", None):
            yield node.image
        # Dive into node groups
        if getattr(node, "type", "") == 'GROUP' and getattr(node, "node_tree", None):
            yield from iter_images_in_node_tree(node.node_tree, visited)


def get_images_from_material(mat):
    imgs = set()
    if mat and mat.use_nodes and mat.node_tree:
        for img in iter_images_in_node_tree(mat.node_tree):
            if img:
                imgs.add(img)
    return imgs


def get_materials_from_selection():
    mats = set()
    for obj in bpy.context.selected_objects:
        for slot in obj.material_slots:
            if slot.material:
                mats.add(slot.material)
    return mats


def get_all_materials():
    return set(bpy.data.materials)


def save_image_data(image: bpy.types.Image, dest_path: Path) -> bool:
    """
    Save packed/generated (or otherwise non-file) images to disk using Blender's encoder.
    Uses DEFAULT_SAVE_EXTENSION and temporarily sets image.file_format accordingly.
    """
    ensure_dir(dest_path.parent)
    ext = dest_path.suffix.lower()
    format_for_ext = {
        ".png": "PNG",
        ".jpg": "JPEG",
        ".jpeg": "JPEG",
        ".tga": "TARGA",
        ".tif": "TIFF",
        ".tiff": "TIFF",
        ".bmp": "BMP",
        ".hdr": "HDR",
        ".exr": "OPEN_EXR",
        ".webp": "WEBP"
    }
    prev_fmt = getattr(image, "file_format", None)
    try:
        if prev_fmt is not None and ext in format_for_ext:
            image.file_format = format_for_ext[ext]
        # Use Blender to write the image buffer
        image.save_render(str(dest_path), scene=bpy.context.scene)
        return True
    except Exception as e:
        print(f"[ERROR] Could not save image data for '{image.name}': {e}")
        return False
    finally:
        if prev_fmt is not None:
            try:
                image.file_format = prev_fmt
            except Exception:
                pass


def export_textures():
    dest_root = Path(abspath(OUTPUT_DIR))
    ensure_dir(dest_root)

    if ONLY_SELECTED_OBJECTS:
        materials = get_materials_from_selection()
    else:
        materials = get_all_materials()

    print(f"[INFO] Exporting textures for {len(materials)} materials -> {dest_root}")

    total_copied = 0
    total_saved = 0
    skipped = 0

    for mat in sorted(materials, key=lambda m: m.name.lower()):
        images = get_images_from_material(mat)
        if not images:
            continue

        mat_name = safe_name(mat.name)
        mat_dir = dest_root / mat_name if PER_MATERIAL_SUBFOLDERS else dest_root
        ensure_dir(mat_dir)

        for img in images:
            # UDIM tiled images
            is_tiled = bool(getattr(img, "is_tiled", False) or getattr(img, "source", "") == 'TILED')
            if is_tiled:
                tiles = getattr(img, "tiles", [])
                for tile in tiles:
                    tile_src = abspath(getattr(tile, "filepath", ""))
                    if tile_src and os.path.exists(tile_src):
                        src_ext = Path(tile_src).suffix
                        base = safe_name(img.name) if not tile_src else safe_name(Path(tile_src).stem)
                        # If we are not using per-material subfolders, prefix with material name for safety
                        if not PER_MATERIAL_SUBFOLDERS and PREFIX_FILENAMES_WITH_MATERIAL:
                            base = f"{mat_name}__{base}"
                        dest = mat_dir / f"{base}_{tile.number}{src_ext}"
                        if dest.exists() and not OVERWRITE:
                            skipped += 1
                            print(f"[SKIP] Exists: {dest}")
                        else:
                            copy_file(tile_src, str(dest))
                            total_copied += 1
                    else:
                        print(f"[WARN] UDIM tile missing/packed for '{img.name}' tile {getattr(tile, 'number', '?')}. Unpack images first to copy.")
                continue

            # Non-UDIM images
            src_path = abspath(getattr(img, "filepath", ""))
            has_src = bool(src_path and os.path.exists(src_path))

            # Decide base filename
            base = safe_name(Path(src_path).stem if has_src else img.name)
            if not PER_MATERIAL_SUBFOLDERS and PREFIX_FILENAMES_WITH_MATERIAL:
                base = f"{mat_name}__{base}"

            # Decide destination path and act
            if has_src:
                dest = mat_dir / f"{base}{Path(src_path).suffix}"
                if dest.exists() and not OVERWRITE:
                    skipped += 1
                    print(f"[SKIP] Exists: {dest}")
                else:
                    copy_file(src_path, str(dest))
                    total_copied += 1
            else:
                # Packed/Generated/Viewer etc. -> save out as PNG (or DEFAULT_SAVE_EXTENSION)
                dest = mat_dir / f"{base}{DEFAULT_SAVE_EXTENSION}"
                if dest.exists() and not OVERWRITE:
                    skipped += 1
                    print(f"[SKIP] Exists: {dest}")
                else:
                    if save_image_data(img, dest):
                        total_saved += 1
                    else:
                        print(f"[ERROR] Failed to save image data for '{img.name}'")

    print(f"[DONE] Copied: {total_copied}, Saved: {total_saved}, Skipped: {skipped}")
    print(f"[OUT]  {dest_root}")


if __name__ == "__main__":
    export_textures()