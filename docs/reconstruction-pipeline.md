# Azur Lane Painting Reconstruction Pipeline

This project reconstructs Azur Lane character paintings from Unity asset bundles. It is mostly automated: the script reads bundle metadata, layer transforms, meshes, and textures, then composites the final image. The main exception is a small set of manual face-position corrections for known problematic assets.

## Input Data

The script expects an Azur Lane `AssetBundles` directory, either:

- at `AssetBundles` under the project root, or
- at the path configured by `ASSET_BUNDLES_ROOT` in `.env`

Relevant bundle groups:

- `dependencies`
  - A Unity bundle used to map painting bundles to their dependent texture bundles.
- `painting/<name>`
  - The main painting bundle for a ship skin.
- `painting/<name>_tex`, `painting/<name>_rw_tex`, `painting/<name>_bj_tex`, etc.
  - Texture bundles referenced by the main painting.
- `paintingface/<name>`
  - Face textures and alternate expressions for the painting.

Optional JSON files in the project root:

- `ship_skin_template.json`
- `ship_data_group.json`
- `secretary_special_ship.json`

These are only used to build numbered output filenames. They are not required for reconstruction itself.

## High-Level Flow

The main reconstruction entrypoint is `wrapped()` in [main.py](/G:/dev/AzurLanePainting/main.py).

For one painting name, the script does this:

1. Resolve bundle dependencies from `dependencies`.
2. Load the main painting bundle from `painting/<name>`.
3. Walk the Unity object tree to collect layers and transform data.
4. Resolve sprite, mesh, and texture references from dependent bundles.
5. Rebuild image layers from mesh UVs when needed.
6. Compute each layer's final placement on the output canvas.
7. Apply manual face offset fixes for known bad cases.
8. Load face textures from `paintingface/<name>`.
9. Composite the final image and save PNG output.

## Step 1: Dependency Resolution

`get_dependencies()` loads the `dependencies` bundle and reads the AssetBundle typetree. It builds a map like:

- `painting/changfeng_2` -> list of bundle paths containing required textures

This is how the script knows which sibling files to open along with the main painting bundle.

There is also a fallback search in `wrapped()`:

- it scans `painting/`
- it includes files whose names look related to the requested painting

That fallback helps in cases where naming variants such as `_hx`, `_n`, `_ex`, `_idolns`, or `_wjz` complicate the dependency lookup.

## Step 2: Reading the Main Painting Bundle

`wrapped()` loads `painting/<name>` with `UnityPy`.

`get_primary()` identifies the bundle's primary asset by reading the Unity `AssetBundle` object and selecting the main item from `m_Container`. That primary object becomes the root for layer traversal.

## Step 3: Traversing the Unity Hierarchy

`get_layers()` recursively walks the Unity object hierarchy starting at the primary game object.

For each object, it extracts:

- object name
- parent relationship
- scale
- size delta
- pivot
- rotation
- bounds
- position
- child references

It intentionally skips some objects such as:

- `shop_hx`
- `shadow`
- `Touch`
- `hx`

These are excluded because they are not part of the final reconstructed painting or are special-case variants the script does not want to render directly.

## Step 4: Resolving Sprites, Meshes, and Textures

While traversing components, `get_layers()` looks for:

- `RectTransform` or `Transform` data for placement
- mesh references (`mMesh`)
- sprite references (`m_Sprite`)

From the sprite typetree, it follows the texture reference and loads the actual `Texture2D` object from the dependent bundles previously opened with `UnityPy`.

At this stage, each layer may have:

- a mesh and a texture
- only a texture
- a special marker such as `face` or `face_sub`

## Step 5: Reconstructing Mesh-Based Layers

Some layers are not stored as simple rectangles. Instead, they are represented by a mesh plus UV coordinates into a source texture.

`get_canvas()` reconstructs these layers:

1. Export the mesh.
2. Read vertex (`v`) and UV (`vt`) data from the exported mesh text.
3. Convert UV coordinates into pixel coordinates on the texture.
4. Crop texture patches corresponding to mesh quads.
5. Place those patches onto a new RGBA canvas using the mesh geometry.
6. Flip vertically where needed to match Unity/Pillow coordinate conventions.

This is the core of the automatic reconstruction. The script is not manually placing image parts by hand; it is deriving them from the Unity mesh and texture mapping data.

## Step 6: Computing Final Layer Placement

After loading all layers, `wrapped()` computes a final `box` for each one.

This uses:

- local size
- pivot
- anchors
- anchored position
- parent transforms
- scale inheritance

The helper nested inside `wrapped()` recursively converts each layer's local transform into a final bounding box in root canvas coordinates.

The script also detects some rounding offsets from `_rw` or matching root layers and uses them to align layers more cleanly on integer pixel boundaries.

## Step 7: Manual Face Fixes

The `face_fix` table near the top of [main.py](/G:/dev/AzurLanePainting/main.py) is the main manual component.

For specific painting names, it adjusts the face layer bounding box:

- left offset
- top offset
- right offset
- bottom offset

This exists because some extracted assets do not align perfectly when reconstructed from raw transform data alone. The rest of the pipeline still remains automated.

## Step 8: Face Variants and Expressions

After base layers are prepared, `wrapped()` loads the matching `paintingface/<name>` bundle.

It searches for:

- main face textures such as `"1"`, `"2"`, etc.
- optional `*_sub` textures used by `face_sub`

For each face expression:

1. Copy the base canvas.
2. Replace the placeholder `face` layer with the expression texture.
3. Replace `face_sub` if a matching sub-face exists.
4. Composite the full image.
5. Save one output PNG per expression.

If no face bundle is found, the script still saves a base painting without face variants.

## Step 9: Rotation and Final Compositing

Before drawing each layer, the script checks for non-zero Z rotation in the stored quaternion. When rotation exists, it:

- computes the rotation angle
- rotates the layer image
- adjusts the box so the pivot still lands correctly

Then it alpha-composites the layer onto the master canvas.

Finally, the script flips the completed canvas vertically and saves it under `output2/`.

## Output Naming

Without the optional JSON metadata, outputs are named from the painting bundle, for example:

- `changfeng_2.png`
- `changfeng_2.1.png`

With the JSON metadata present, the script prefixes a ship/group ID when possible.

## Why Some Entries Fail

Common failure modes in this project are data-related, not algorithm-related:

- the configured `ASSET_BUNDLES_ROOT` points to the wrong place
- the `dependencies` bundle is missing or not readable
- the main `painting/<name>` bundle exists, but related texture bundles are missing
- a bundle naming variant does not match the heuristics in `wrapped()`

In those cases, the script may report missing textures or fail to reconstruct a specific painting while succeeding on others.

## Batch Behavior

The `all` command processes every painting bundle returned from `painting/`.

It writes run state to `output2/all.log` and resumes by skipping entries already marked `OK` in prior runs. Failed or unprocessed entries are retried on the next batch run.

## Summary

This project reconstructs paintings automatically from Unity data:

- hierarchy and placement come from Unity transforms
- image fragments come from referenced textures
- irregular pieces are rebuilt from mesh UVs
- alternate expressions come from `paintingface`

The only significant manual layer is the per-painting `face_fix` offset table used to correct known alignment problems.
