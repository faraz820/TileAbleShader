import bpy

# Get the current context and the list of selected objects
context = bpy.context
selected_objects = context.selected_objects

# Check if there are any selected objects
if not selected_objects:
    print("No objects selected. Please select one or more mesh objects.")
else:
    print(f"Processing {len(selected_objects)} selected objects...")

    # Loop through each selected object
    for obj in selected_objects:
        # Ensure the object is a mesh and has UV maps
        if obj.type == 'MESH' and obj.data.uv_layers:
            
            uv_layers = obj.data.uv_layers
            
            # Check if there is more than one UV map to begin with
            if len(uv_layers) > 1:
                print(f"Object '{obj.name}' has {len(uv_layers)} UV maps. Cleaning up...")
                
                # The first UV map is at index 0. We want to delete all others.
                # A safe way to do this is to repeatedly remove the second item
                # in the list until only one remains.
                while len(uv_layers) > 1:
                    # Remove the layer at index 1 (the second in the list)
                    # The list automatically shrinks, and the next layer moves
                    # to index 1, so the loop continues correctly.
                    uv_layers.remove(uv_layers[1])
                
                print(f" -> Kept '{uv_layers[0].name}' and removed others.")
            else:
                print(f"Object '{obj.name}' has only one UV map. Skipping.")
        elif obj.type != 'MESH':
            print(f"Skipping '{obj.name}' as it is not a mesh object.")

    print("\nScript finished.")