# Re-export a GLB with Draco mesh compression (same as the frame build scripts use).
# Opaque textures larger than 2048 px are scaled down and stored as JPEG; decals with alpha stay PNG.
#   blender -b --factory-startup -P design/3d/compress_glb.py -- in.glb out.glb
import bpy, sys
a = sys.argv[sys.argv.index('--') + 1:]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=a[0])
tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH')
for img in bpy.data.images:
    w, h = img.size
    import numpy as np
    arr = np.empty(w * h * img.channels, dtype=np.float32)
    if w * h:
        img.pixels.foreach_get(arr)
    opaque = img.channels < 4 or w * h == 0 or float(arr[3::4].min()) > 0.999
    if opaque and max(w, h) > 2048:
        k = 2048 / max(w, h)
        img.scale(int(w * k), int(h * k))
        img.file_format = 'JPEG'
        print('RESIZED', img.name, img.size[:])
print('TRIS', tris, 'IMAGES', [(i.name, tuple(i.size), i.file_format) for i in bpy.data.images])
bpy.ops.export_scene.gltf(filepath=a[1], export_format='GLB', export_draco_mesh_compression_enable=True,
                          export_draco_mesh_compression_level=6, export_image_format='AUTO', export_jpeg_quality=88, export_apply=True)
