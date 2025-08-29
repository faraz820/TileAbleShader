import os
from PIL import Image

# --- CONFIGURATION ---

# 1. Set the path to your main folder containing all the material folders.
#    Example: "C:/Users/YourUser/Desktop/My_Textures"
INPUT_DIR = r"E:\video game art\HauntedGame\Textures" 

# 2. Set the path where you want to save the final 4K atlas images.
#    Example: "C:/Users/YourUser/Desktop/Output_Atlases"
OUTPUT_DIR = r"E:\video game art\HauntedGame\Textures"

# 3. Define keywords to identify texture types. The script will look for these
#    substrings in the filenames. It's case-insensitive.
DIFFUSE_KEYWORDS = ['diffuse', 'albedo', 'color', 'basecolor', 'col']
NORMAL_KEYWORDS = ['normal', 'norm', 'nrm']
# Mask maps can be complex. This script assumes a single mask file.
# Common masks are Roughness, Metallic, Ambient Occlusion (often packed in R,G,B channels).
# Keywords could be 'mask', 'arm', 'orm', 'roughness', 'metallic', 'specular', 'gloss'
MASK_KEYWORDS = ['mask', 'roughness', 'metallic', 'specular', 'gloss']

# --- ATLAS SETTINGS ---
ATLAS_SIZE = 4096
TEXTURE_SIZE = 1024
GRID_DIM = ATLAS_SIZE // TEXTURE_SIZE  # This will be 4 for a 4x4 grid
MAX_TEXTURES_PER_ATLAS = GRID_DIM * GRID_DIM # 16

# --- SCRIPT LOGIC (No need to edit below this line) ---

def find_texture(directory, keywords):
    """Searches a directory for a file containing any of the given keywords."""
    for filename in os.listdir(directory):
        lower_filename = filename.lower()
        # Ensure we don't accidentally pick an atlas we just generated
        if "atlas" in lower_filename:
            continue
        if any(keyword in lower_filename for keyword in keywords):
            return os.path.join(directory, filename)
    return None

def create_atlases():
    """Main function to create the texture atlases."""
    if not os.path.isdir(INPUT_DIR):
        print(f"Error: Input directory not found at '{INPUT_DIR}'")
        return

    if not os.path.exists(OUTPUT_DIR):
        print(f"Output directory not found. Creating it at '{OUTPUT_DIR}'")
        os.makedirs(OUTPUT_DIR)

    # Get a sorted list of material sub-directories
    try:
        # Filter out any potential output directories or non-directory files
        all_items = [os.path.join(INPUT_DIR, d) for d in os.listdir(INPUT_DIR)]
        material_dirs = sorted([d for d in all_items if os.path.isdir(d)])
        
        # Get just the folder names, not the full path, for processing
        material_dir_names = [os.path.basename(d) for d in material_dirs]

    except FileNotFoundError:
        print(f"Error: Could not read the contents of '{INPUT_DIR}'. Please check the path.")
        return

    if not material_dir_names:
        print("No material sub-directories found in the input folder.")
        return

    print(f"Found {len(material_dir_names)} material folders.")

    # Process directories in chunks of 16
    for i in range(0, len(material_dir_names), MAX_TEXTURES_PER_ATLAS):
        chunk = material_dir_names[i:i + MAX_TEXTURES_PER_ATLAS]
        atlas_index = i // MAX_TEXTURES_PER_ATLAS
        
        print(f"\n--- Processing Atlas Set {atlas_index} ---")

        # Create blank 4K canvases for this chunk with transparent backgrounds
        # The mode is 'RGBA' and the color is (R, G, B, Alpha)
        # (0, 0, 0, 0) is fully transparent black.
        diffuse_atlas = Image.new('RGBA', (ATLAS_SIZE, ATLAS_SIZE), (0, 0, 0, 0))
        normal_atlas = Image.new('RGBA', (ATLAS_SIZE, ATLAS_SIZE), (0, 0, 0, 0))
        mask_atlas = Image.new('RGBA', (ATLAS_SIZE, ATLAS_SIZE), (0, 0, 0, 0))

        # Iterate through the materials for the current atlas
        for idx, material_name in enumerate(chunk):
            material_path = os.path.join(INPUT_DIR, material_name)
            
            # Calculate grid position (top-left corner for pasting)
            row = idx // GRID_DIM
            col = idx % GRID_DIM
            paste_x = col * TEXTURE_SIZE
            paste_y = row * TEXTURE_SIZE
            
            print(f"  Processing '{material_name}' -> Atlas position ({row}, {col})")

            # --- 1. Process Diffuse/Albedo Map ---
            diffuse_path = find_texture(material_path, DIFFUSE_KEYWORDS)
            if diffuse_path:
                try:
                    with Image.open(diffuse_path) as img:
                        # Resize and convert to RGBA to ensure it has an alpha channel
                        img_resized = img.resize((TEXTURE_SIZE, TEXTURE_SIZE), Image.Resampling.LANCZOS)
                        img_rgba = img_resized.convert('RGBA')
                        # Paste using the image's own alpha channel as the mask
                        diffuse_atlas.paste(img_rgba, (paste_x, paste_y), img_rgba)
                except Exception as e:
                    print(f"    - Could not process diffuse map {diffuse_path}: {e}")
            else:
                print(f"    - No diffuse map found for '{material_name}'. Leaving transparent.")

            # --- 2. Process Normal Map ---
            normal_path = find_texture(material_path, NORMAL_KEYWORDS)
            if normal_path:
                try:
                    with Image.open(normal_path) as img:
                        img_resized = img.resize((TEXTURE_SIZE, TEXTURE_SIZE), Image.Resampling.LANCZOS)
                        img_rgba = img_resized.convert('RGBA')
                        normal_atlas.paste(img_rgba, (paste_x, paste_y), img_rgba)
                except Exception as e:
                    print(f"    - Could not process normal map {normal_path}: {e}")
            else:
                print(f"    - No normal map found for '{material_name}'. Leaving transparent.")

            # --- 3. Process Mask Map ---
            mask_path = find_texture(material_path, MASK_KEYWORDS)
            if mask_path:
                try:
                    with Image.open(mask_path) as img:
                        img_resized = img.resize((TEXTURE_SIZE, TEXTURE_SIZE), Image.Resampling.LANCZOS)
                        img_rgba = img_resized.convert('RGBA')
                        mask_atlas.paste(img_rgba, (paste_x, paste_y), img_rgba)
                except Exception as e:
                    print(f"    - Could not process mask map {mask_path}: {e}")
            else:
                print(f"    - No mask map found for '{material_name}'. Leaving transparent.")

        # Save the completed atlases for this chunk
        diffuse_atlas.save(os.path.join(OUTPUT_DIR, f'Diffuse_Atlas_{atlas_index}.png'))
        normal_atlas.save(os.path.join(OUTPUT_DIR, f'Normal_Atlas_{atlas_index}.png'))
        mask_atlas.save(os.path.join(OUTPUT_DIR, f'Mask_Atlas_{atlas_index}.png'))
        
        print(f"\n--- Atlas Set {atlas_index} saved successfully! ---")

if __name__ == '__main__':
    create_atlases()