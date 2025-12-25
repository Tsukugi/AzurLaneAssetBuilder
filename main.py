import UnityPy
from PIL import Image
import os
from pathlib import Path
import re
import math
import json
import sys
import traceback
from argparse import ArgumentParser, RawDescriptionHelpFormatter
from datetime import datetime


def load_dotenv(dotenv_path=".env"):
    env_file = Path(dotenv_path)
    if not env_file.exists():
        return
    for raw_line in env_file.read_text(encoding="utf8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


load_dotenv()
root = os.environ.get("ASSET_BUNDLES_ROOT", "AssetBundles")
output_root = Path("output")
saveMesh = False
# face offset, I think most of these also exist in the game, only test on CN assets (iOS: $paintinghash$594$3797e24395a3763b)
face_fix = {
    "longxiang_3": [-1, 0, -1, 0],
    "u110_6_n": [0, -1, 0, -1],
    "hamanii": [0, 0, 0, 0],
    "xia": [0, 0, 0, 0],
    "kelifulan_6_n": [0, -1, 0, -1],
    "baerdimo_6_n": [0, -1, 0, -1],
    "yalisangna_2_n": [0, -1, 0, -1],
    "yalisangna_2_n_hx": [0, -1, 0, -1],
    "xifujiniya": [0, 0, 0, 1],
    "qiye_8_n": [0, -1, 0, -1],
    "xiefeierde_3_n": [0, -1, 0, -1],
    "xiefeierde_4": [0, 0, 0, -1],
    "manchesite_3_n": [0, -1, 0, -1],
    "ouruola_3": [0, 0, -1, 0],
    "ouruola_h": [0, -1, 0, -1],
    "safuke": [0, 0, 0, -1],
    "safuke_hx": [0, 0, 0, -1],
    "yueke_h_n": [0, -1, 0, -1],
    "guanghui": [0, 0, -1, 0],
    "shengli": [0, -1, 0, -1],
    "chuixue_3": [0, 0, 0, 0],
    "shenxue_3_n": [0, -1, 0, -1],
    "xiao_4_n": [0, -1, 0, -1],
    "xiao_5_n": [0, -1, 0, -1],
    "jiahe_4_n": [0, -1, 0, -1],
    "dafeng_5": [-1, 0, -1, 0],
    "xipeierhaijunshangjiang_3_n": [0, -1, 0, -1],
    "ougen": [0, 0, 0, 0],
    "ougen_hx": [0, 0, 0, 0],
    "bisimai_h_n": [0, -5, 0, -5],
    "huonululu_5_n": [0, -1, 0, -1],
    "dachao_2": [0, 0, 1, 0],
    "lemaer_4_n": [0, -1, 0, -1],
    "mingniabolisi": [0, 0, 0, -1],
    "mingniabolisi_hx": [0, 0, 0, -1],
    "mingniabolisi_3": [-1, 0, -1, 0],
    "mingniabolisi_3_n": [-1, 0, -1, 0],
    "heizewude": [0, 0, 0, 0],
    "u73_4_n": [0, -1, 0, -1],
    "edu": [0, 0, 0, 0],
    "shuixingjinian_3_n": [0, -1, 0, -1],
    "qiabayefu_2": [0, 0, 0, -1],
    "qiabayefu_2_n": [0, 0, 0, -1],
    "linuo_5_n": [0, -1, 0, -1],
    "changbo_4_n": [0, -1, 0, -1],
    "wokelan_2_n": [0, -1, 0, -1],
    "hemin_4": [-1, 0, -1, 0],
    "xiongye_3_n": [0, -1, 0, -1],
    "wenqinzuojiaobeidi": [1, 0, 1, 0],
    "talin_2_n": [0, -1, 0, -1],
    "moermansike": [0, -1, 0, -1],
    "moermansike_n": [0, -1, 0, -1],
    "weineituo_hx": [0, 0, -1, 0],
    "weineituo_n_hx": [0, 0, -1, 0],
    "weineituo_wjz_hx": [0, 0, -1, 0],
    "tuolichaili_2_n": [0, -1, 0, -1],
    "tikangdeluojia_2": [0, -1, 0, -1],
    "tikangdeluojia_2_hx": [0, -1, 0, -1],
    "tikangdeluojia_2_n": [0, -1, 0, -1],
    "tikangdeluojia_2_n_hx": [0, -1, 0, -1],
    "jiujinshan_4_n": [0, -1, 0, -1],
    "boyixi_5_n": [0, -1, 0, -1],
    "kalvbudisi_3_n": [0, -1, 0, -1],
    "fuerjia_2_n": [0, -1, 0, -1],
    "yueke_ger_3_n": [0, -1, 0, -1],
    "texiusi_2_n": [0, 1, 0, -2],
    "xufulun_2_n": [0, -1, 0, -1],
    "xiusidunii_2_n": [0, -1, 0, -1],
    "jinluhao_2_n": [0, -1, 0, -1],
    "songdiao_2_n": [0, -1, 0, -1],
    "huanchang_2_n": [-1, 0, -1, 0],
    "jianwu_3_n": [0, -1, 0, -1],
    "bailong_2_n": [0, -1, 0, -1],
    "safuke_xinshou": [0, 0, 0, -1],
    "chicheng_alter": [0, 0, -1, 0],
    "chicheng_alter_n": [0, 0, -1, 0],
    "rightchicheng_alter": [0, 0, -1, 0],
    "rightchicheng_alter_n": [0, 0, -1, 0],
    "bulunnusi_3": [-1, 0, -1, 0],
    "bulunnusi_3_n": [-1, 0, -1, 0],
}


def log_message(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")


def fail(message, exit_code=1):
    print(f"Error: {message}", file=sys.stderr)
    raise SystemExit(exit_code)


def validate_asset_root():
    asset_root = Path(root)
    if not asset_root.exists():
        raise FileNotFoundError(
            f'Asset bundle root "{asset_root}" does not exist. '
            "Set ASSET_BUNDLES_ROOT in .env or place AssetBundles under the project root."
        )
    if not asset_root.is_dir():
        raise NotADirectoryError(f'Asset bundle root "{asset_root}" is not a directory.')
    return asset_root


def require_bundle_assets(env, bundle_path):
    if not env.assets:
        raise FileNotFoundError(
            f'No Unity assets were loaded from "{bundle_path}". '
            "Make sure the AssetBundles data exists and the file is a valid Azur Lane asset bundle."
        )
    return env.assets[0]


def get_id_dict():
    painting2id = {}
    if os.path.exists("ship_skin_template.json") and os.path.exists("ship_data_group.json") and os.path.exists("secretary_special_ship.json"):
        group2id = {}
        with open("ship_data_group.json", "r", encoding="utf8") as f1:
            group_map = json.load(f1)
        for key in group_map:
            group_type = group_map[key]["group_type"]
            group2id[group_type] = key
        with open("ship_skin_template.json", "r", encoding="utf8") as f2:
            skin_map = json.load(f2)
        for key in dict(reversed(list(skin_map.items()))):
            painting_name = skin_map[key]["painting"].lower()
            if group2id.get(skin_map[key]["ship_group"]):
                painting2id[painting_name] = group2id[skin_map[key]["ship_group"]]
        for key in dict(reversed(list(skin_map.items()))):
            painting_name = skin_map[key]["painting"].lower()
            if painting2id.get(painting_name) == None:
                painting2id[painting_name] = str(skin_map[key]["ship_group"])
        with open("secretary_special_ship.json", "r", encoding="utf8") as f3:
            child_map = json.load(f3)
        for key in child_map:
            if key.isnumeric():
                child_painting = child_map[key].get("painting")
                painting2id[child_painting] = str(child_map[key]["group"])
    return painting2id


def custom_round(n):
    floor_value = math.floor(n)
    decimal_part = n - floor_value
    if decimal_part == 0.5:
        return floor_value + 1
    else:
        return round(n)


def get_canvas(layer):
    texture = layer["texture"].image
    size = layer["size"]
    v_raw = []
    vt_raw = []
    for line in layer["mesh"].export().splitlines():
        if line.startswith("v "):
            vertex = line.split(" ")[1:]
            v_raw.append([int(n) for n in vertex])
        if line.startswith("vt "):
            vertex = line.split(" ")[1:]
            vt_raw.append([float(n) for n in vertex])
    assert len(v_raw) == len(vt_raw), "Unequal number of mesh vertices to texture vertices."
    v = [[-x, y] for x, y, z in v_raw]
    w = texture.width
    h = texture.height
    vt = [[w * x, h * (1 - y)] for x, y in vt_raw]
    patches = []
    canvas_width = 0
    canvas_height = 0
    for i in range(int(len(vt) / 4)):
        patch = texture.crop((custom_round(vt[i * 4 + 1][0]), custom_round(vt[i * 4 + 1][1]), custom_round(vt[i * 4 + 3][0]), custom_round(vt[i * 4 + 3][1])))
        canvas_width = max(canvas_width, v[i * 4][0] + patch.width)
        canvas_height = max(canvas_height, v[i * 4 + 2][1])
        patches.append(patch)
    canvas = Image.new("RGBA", (custom_round(max(size["x"], canvas_width)), custom_round(max(size["y"], canvas_height))))
    for i, patch in enumerate(patches):
        canvas.alpha_composite(
            patch.convert("RGBA").transpose(Image.Transpose.FLIP_TOP_BOTTOM),
            (
                custom_round(v[i * 4][0]),
                custom_round(v[i * 4 + 2][1] - patch.height),
            ),
        )
    # qiabayefu_2_n
    if canvas.width > size["x"] or canvas.height > size["y"]:
        bbox = canvas.getbbox()
        if bbox:
            left, upper, right, lower = bbox
            new_bbox = (0, 0, max(right, size["x"]), max(lower, size["y"]))
        else:
            new_bbox = (0, 0, size["x"], size["y"])
        canvas = canvas.crop(new_bbox)
    canvas = canvas.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if saveMesh:
        os.makedirs(output_root / "mesh", exist_ok=True)
        canvas.save(output_root / "mesh" / f"{layer['name']}.png")
    return canvas


def get_primary(asset):
    # Returns typetree of the primary asset (as reported by the AssetBundle).
    bundle = asset.objects[1]  # m_PathID is always 1 for the AssetBundle
    if bundle.type.name != "AssetBundle":  # in case the above isn't true
        # print("Object at m_PathID=1 is not an AssetBundle.\nSearching for AssetBundle...")
        found = False
        for value in asset.values():
            if value.type.name == "AssetBundle":
                bundle = value
                # print("AssetBundle found at m_PathID=", bundle.path_id, ".", sep="")
                found = True
                break
        assert found, "No AssetBundle found."
    bundletree = bundle.read_typetree()
    # haitian_5
    primaryid = bundletree["m_Container"][-1][1]["asset"]["m_PathID"]
    primary = asset.objects[primaryid]
    return primaryid, primary.read_typetree()


def get_dependencies():
    # Returns dependency map linking asset files to their texture files.
    dependencies_path = Path(root, "dependencies")
    env = UnityPy.load(str(dependencies_path))
    id, primary = get_primary(require_bundle_assets(env, dependencies_path))
    dependencies = {}
    for m_Value in primary["m_Values"]:
        m_FileName = re.sub(r"^.*?(/painting/.*)?$", r"\g<1>", m_Value["m_FileName"])[1:]
        # m_FileName = re.sub('^.*?(/painting(?:face)?/.*)?$', '\g<1>', m_Value['m_FileName'])[1:] # includes paintingface
        if m_FileName:
            # if m_FileName.endswith('_tex'):
            #     if m_Value['m_Dependencies']:
            #         print('Texture file includes dependencies:',  m_FileName)
            # elif not m_Value['m_Dependencies']:
            #     print('Non-texture file without dependencies:', m_FileName)
            dependencies.setdefault(m_FileName, m_Value["m_Dependencies"])
    return dependencies


def list_painting_files():
    validate_asset_root()
    painting_root = Path(root, "painting")
    if not painting_root.exists():
        raise FileNotFoundError(
            f'Painting directory "{painting_root}" does not exist. '
            "Check ASSET_BUNDLES_ROOT and make sure the Azur Lane AssetBundles are available."
        )

    paintingfiles = []
    for root2, dirs, files in os.walk(painting_root):
        for file in files:
            if not file.endswith("_tex"):
                paintingfiles.append(file)
    return sorted(set(paintingfiles))


def is_background_layer(layer_name, painting_name):
    return layer_name == f"{painting_name}_bj" or layer_name.endswith("_bj") or "_bj_" in layer_name


def read_logged_ok_entries(log_path):
    if not log_path.exists():
        return set()

    completed = set()
    with open(log_path, "r", encoding="utf8") as log_file:
        for line in log_file:
            if line.startswith("OK "):
                completed.add(line[3:].strip())
    return completed


def run_all_paintings(id_dict, debug, log_path=output_root / "all.log", render_mode="full"):
    paintingfiles = list_painting_files()
    completed = read_logged_ok_entries(log_path)
    pending_files = [file for file in paintingfiles if file not in completed]
    os.makedirs(log_path.parent, exist_ok=True)

    success_count = 0
    failure_count = 0
    skipped_count = len(paintingfiles) - len(pending_files)
    with open(log_path, "a", encoding="utf8") as log_file:
        if log_file.tell() > 0:
            log_file.write("\n")
        log_file.write(f"all run started: {datetime.now().isoformat()}\n")
        log_file.write(f"mode: {render_mode}\n")
        log_file.write(f"asset root: {root}\n")
        log_file.write(f"entries: {len(paintingfiles)}\n\n")
        log_file.write(f"skipped already OK: {skipped_count}\n")
        log_file.write(f"remaining to try: {len(pending_files)}\n\n")
        log_message(f"{render_mode} batch started: total={len(paintingfiles)}, skipped={skipped_count}, remaining={len(pending_files)}")

        for index, file in enumerate(pending_files, start=1):
            try:
                log_message(f"[{index}/{len(pending_files)}] processing {file}")
                wrapped(file, id_dict, debug, render_mode=render_mode)
                log_file.write(f"OK {file}\n")
                log_file.flush()
                success_count += 1
                log_message(f"[{index}/{len(pending_files)}] OK {file}")
            except Exception as exc:
                failure_count += 1
                log_message(f"[{index}/{len(pending_files)}] FAIL {file}: {exc}")
                log_file.write(f"FAIL {file}: {exc}\n")
                log_file.write(traceback.format_exc())
                log_file.write("\n")
                log_file.flush()

        log_file.write("\n")
        log_file.write(f"summary ok={success_count} fail={failure_count} skipped={skipped_count}\n")

    log_message(f"{render_mode} batch complete: ok={success_count}, fail={failure_count}, skipped={skipped_count}, log={log_path}")


def get_output_filename(painting_name, id_dict):
    if not id_dict:
        return painting_name
    normalized = (
        painting_name.replace("_wjz", "")
        .replace("_hx", "")
        .replace("_ex", "")
        .replace("_idolns", "_idol")
        .replace("_npc", "__nnpc")
        .replace("_n", "")
    )
    return id_dict.get(normalized, "999999") + "_" + painting_name


def get_layers(asset, textures, layers={}, id=None, parent=None):
    if id is None:
        id, gameobject = get_primary(asset)
    else:
        gameobject = asset[id].read_typetree()

    if gameobject["m_Name"] == "shop_hx":
        return
    if gameobject["m_Name"] == "shadow":
        return
    if gameobject["m_Name"] == "Touch":
        return
    if gameobject["m_Name"] == "hx":
        return
    if "m_Component" not in gameobject:
        return

    children = None
    mesh_id = None
    entry = {}
    entry["name"] = gameobject["m_Name"]
    for ptr in gameobject["m_Component"]:
        component_id = ptr["component"]["m_PathID"]
        component = asset[component_id]
        tree = component.read_typetree()
        # print(gameobject["m_Name"],component.type.name,tree,"\n")
        if component.type.name == "RectTransform":
            entry["scale"] = tree["m_LocalScale"]
            if parent == None or entry["name"] == "layers":
                entry["scale"] = {"x": 1, "y": 1, "z": 1}
            entry["delta"] = tree["m_SizeDelta"]
            entry["pivot"] = tree["m_Pivot"]
            entry["rotation"] = tree["m_LocalRotation"]

            # calculate true m_LocalPosition
            anchormin = tree["m_AnchorMin"]
            anchormax = tree["m_AnchorMax"]
            anchorpos = tree["m_AnchoredPosition"]
            if parent is None:
                entry["bound"] = entry["delta"]
                entry["position"] = {"x": entry["delta"]["x"] * entry["pivot"]["x"], "y": entry["delta"]["y"] * entry["pivot"]["y"]}
            else:
                pl = layers[parent]
                entry["bound"] = {
                    "x": (pl["bound"]["x"] * (anchormax["x"] - anchormin["x"]) + entry["delta"]["x"]) * entry["scale"]["x"],
                    "y": (pl["bound"]["y"] * (anchormax["y"] - anchormin["y"]) + entry["delta"]["y"]) * entry["scale"]["y"],
                }  # bounding box width and height
                entry["position"] = {
                    "x": anchorpos["x"] + pl["bound"]["x"] * (anchormax["x"] - anchormin["x"]) * entry["pivot"]["x"] + pl["bound"]["x"] * anchormin["x"] - pl["bound"]["x"] * pl["pivot"]["x"],
                    "y": anchorpos["y"] + pl["bound"]["y"] * (anchormax["y"] - anchormin["y"]) * entry["pivot"]["y"] + pl["bound"]["y"] * anchormin["y"] - pl["bound"]["y"] * pl["pivot"]["y"],
                }  # pivot in relation to parent pivot
            if (gameobject["m_Name"] == "face" and "parent" not in layers[parent]) or (gameobject["m_Name"] == "face_sub" and layers[parent]["name"] == "face"):
                entry["size"] = entry["delta"]
            children = tree["m_Children"]
        # bisimaiz
        if component.type.name == "Transform" and children == None and "m_Children" in tree:
            entry["scale"] = tree["m_LocalScale"]
            if parent == None or entry["name"] == "layers":
                entry["scale"] = {"x": 1, "y": 1, "z": 1}
            entry["delta"] = {"x": 0, "y": 0}
            entry["pivot"] = {"x": 0.5, "y": 0.5}
            entry["rotation"] = tree["m_LocalRotation"]
            entry["bound"] = {"x": 0, "y": 0}
            entry["position"] = {"x": 0, "y": 0}
            children = tree["m_Children"]
        if "mMesh" in tree:
            mesh_id = tree["mMesh"]["m_PathID"]
            sprite_id = tree["m_Sprite"]["m_PathID"]
            entry["size"] = tree["mRawSpriteSize"]
        # xiefeierde_3
        elif "m_Sprite" in tree and entry["name"] != "face" and entry["name"] != "face_sub":
            entry["isImage"] = True
            mesh_id = 0
            sprite_id = tree["m_Sprite"]["m_PathID"]
            entry["size"] = entry["delta"]
    if mesh_id is not None:
        texas = {}
        for i in range(len(textures.assets)):
            texas = texas | textures.assets[i].objects
        try:
            entry["mesh"] = texas[mesh_id].read()
        except:
            # print("No mesh found.")
            pass
        try:
            sprite = texas[sprite_id].read_typetree()
            if "_shophx" not in sprite["m_Name"]:
                texture_id = sprite["m_RD"]["texture"]["m_PathID"]
                entry["texture"] = texas[texture_id].read()
        except:
            # do not report missing touming_tex
            if sprite_id not in [-1941817362335269276, -627025325541918145, 0]:
                print(entry["name"], "missing texture file")
    if parent is not None:
        entry["parent"] = parent

    layers[id] = entry

    if children is not None:
        for rt_ptr in children:
            rt_id = rt_ptr["m_PathID"]
            rt = asset[rt_id].read_typetree()
            child_id = rt["m_GameObject"]["m_PathID"]
            get_layers(asset, textures, layers, child_id, id)


def wrapped(painting_name, id_dict={}, debug=False, render_mode="full"):
    if "_tex" in painting_name:
        print('Please enter the filename without the "_tex" suffix.')
        return
    if painting_name in ["mat", "mat_v1f1", "jinluhao_hx", "jinluhao_n_hx", "dafeng_6_shophx", "haifeng_3_n_rw"]:
        return
    print("\nstart", painting_name)

    depmap = get_dependencies()
    depfiles = depmap.get("painting/{}".format(painting_name))
    depfiles_ex = [
        "painting/{}".format(f.name)
        for f in Path(root, "painting").iterdir()
        if (f.is_file() and painting_name.replace("_hx", "").replace("_npc", "__nnpc").replace("_n", "").replace("_ex", "").replace("_idolns", "_idol").replace("_wjz", "") in f.name)
    ]
    textures = UnityPy.load(*["{}/{}".format(root, fn) for fn in list(set(depfiles or []) | set(depfiles_ex))])

    painting_path = Path(root, "painting", painting_name)
    env = UnityPy.load(str(painting_path))
    layers = {}
    get_layers(require_bundle_assets(env, painting_path), textures, layers)

    def get_position_box(layer, x=None, y=None, w=None, h=None):
        if x is None or y is None:
            x = layer["bound"]["x"] * layer["pivot"]["x"] - layer["position"]["x"]
            y = layer["bound"]["y"] * layer["pivot"]["y"] - layer["position"]["y"]
            w = layer["bound"]["x"]
            h = layer["bound"]["y"]
        if "parent" in layer:
            parent = layers[layer["parent"]]
            # xiaotiane_2:hx
            w *= parent["scale"]["x"]
            h *= parent["scale"]["y"]
            x = x * parent["scale"]["x"] - parent["position"]["x"]
            y = y * parent["scale"]["y"] - parent["position"]["y"]
            return get_position_box(parent, x, y, w, h)
        return [-x, -y, w - x, h - y]

    for i in layers:
        layer = layers[i]
        if "size" in layer:
            layer["box"] = get_position_box(layer)
    fix = [0, 0]
    rw_flag = False
    for i in layers:
        layer = layers[i]
        if "box" in layer:
            if "_rw" in layer["name"]:
                fix[0] = custom_round(layer["box"][0]) - layer["box"][0]
                fix[1] = custom_round(layer["box"][1]) - layer["box"][1]
                rw_flag = True
    # wuzang_n, wuzang_s, qiabayefu_2
    if rw_flag == False:
        for i in layers:
            layer = layers[i]
            if "box" in layer and "parent" not in layer:
                name = layer["name"]
                for i in layers:
                    layer = layers[i]
                    if "box" in layer and "parent" in layer and (layer["name"] == name or layer["name"] == "paint"):
                        fix[0] = custom_round(layer["box"][0]) - layer["box"][0]
                        fix[1] = custom_round(layer["box"][1]) - layer["box"][1]
                        break
                break
    for i in layers:
        layer = layers[i]
        if "box" in layer:
            if layer["name"] == "face":
                layer["box"][0] += fix[0] + face_fix.get(painting_name, [0, 0, 0, 0])[0]
                layer["box"][1] += fix[1] + face_fix.get(painting_name, [0, 0, 0, 0])[1]
                layer["box"][2] += fix[0] + face_fix.get(painting_name, [0, 0, 0, 0])[2]
                layer["box"][3] += fix[1] + face_fix.get(painting_name, [0, 0, 0, 0])[3]
            layer["box"][2] = custom_round(layer["box"][0]) + layer["box"][2] - layer["box"][0]
            layer["box"][3] = custom_round(layer["box"][1]) + layer["box"][3] - layer["box"][1]
            layer["box"][0] = custom_round(layer["box"][0])
            layer["box"][1] = custom_round(layer["box"][1])
    def include_layer(layer):
        if "size" not in layer:
            return False
        if render_mode == "background":
            return is_background_layer(layer["name"], painting_name)
        return True

    boxes = [layer["box"] for layer in layers.values() if include_layer(layer)]
    if not boxes:
        raise ValueError(f'No layers matched mode "{render_mode}" for "{painting_name}".')
    if boxes:
        x0, y0 = min(box[0] for box in boxes), min(box[1] for box in boxes)
        x1, y1 = max(box[2] for box in boxes), max(box[3] for box in boxes)
    for i in layers:
        layer = layers[i]
        if "box" in layer:
            layer["box"][0] = layer["box"][0] - x0
            layer["box"][1] = layer["box"][1] - y0
            layer["box"][2] = layer["box"][2] - x0
            layer["box"][3] = layer["box"][3] - y0
            if debug:
                print("box", layer["name"], layer["box"])
    try:
        master = Image.new("RGBA", (custom_round(x1 - x0), custom_round(y1 - y0)))
    except:
        print(painting_name, "failed")
        return

    if painting_name == "changfeng_2":
        front_layer = None
        for key, value in layers.items():
            if value.get("name") == "changfeng_2_bj":
                front_layer = key
                break
        if front_layer:
            layers[front_layer] = layers.pop(front_layer)

    canvases = []
    for i in layers:
        layer = layers[i]
        if not include_layer(layer):
            continue
        if "mesh" in layer and "texture" in layer:
            canvas = get_canvas(layer)
            canvas = canvas.resize(
                (
                    custom_round(canvas.width * ((layer["box"][2] - layer["box"][0]) or layer["size"]["x"]) / layer["size"]["x"]),
                    custom_round(canvas.height * ((layer["box"][3] - layer["box"][1]) or layer["size"]["y"]) / layer["size"]["y"]),
                ),
                Image.BILINEAR,
            ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            canvases.append([canvas, layer])
        elif "texture" in layer:
            canvas = layer["texture"].image.convert("RGBA")
            if saveMesh:
                os.makedirs(output_root / "mesh", exist_ok=True)
                canvas.save(output_root / "mesh" / f"{layer['name']}.png")
            canvas = canvas.resize(
                (
                    custom_round((layer["box"][2] - layer["box"][0]) or canvas.width),
                    custom_round((layer["box"][3] - layer["box"][1]) or canvas.height),
                ),
                Image.BILINEAR,
            ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
            canvases.append([canvas, layer])
        elif layer["name"] == "face":
            canvas = "face"
            canvases.append([canvas, layer])
        elif layer["name"] == "face_sub":
            canvas = "face_sub"
            canvases.append([canvas, layer])

    os.makedirs(output_root, exist_ok=True)
    face0_flag = False
    faces = None
    if render_mode == "full":
        face_path = Path(root, "paintingface", painting_name.replace("_npc", "__nnpc").replace("_n", "").replace("_ex", ""))
        faces = UnityPy.load(str(face_path))
        if len(faces.assets) == 0 and "_hx" in painting_name:
            face_path = Path(root, "paintingface", painting_name.replace("_hx", "").replace("_npc", "__nnpc").replace("_n", "").replace("_ex", ""))
            faces = UnityPy.load(str(face_path))
        if len(faces.assets) == 0 and "_wjz" in painting_name:
            face_path = Path(root, "paintingface", painting_name.replace("_hx", "").replace("_npc", "__nnpc").replace("_n", "").replace("_ex", "").replace("_wjz", ""))
            faces = UnityPy.load(str(face_path))
        if len(faces.assets) == 0 and "_idolns" in painting_name:
            face_path = Path(root, "paintingface", painting_name.replace("_hx", "").replace("_npc", "__nnpc").replace("_n", "").replace("_ex", "").replace("_idolns", "_idol"))
            faces = UnityPy.load(str(face_path))
    filename = get_output_filename(painting_name, id_dict)
    if render_mode == "background":
        output_dir = output_root / "bg"
        os.makedirs(output_dir, exist_ok=True)
    else:
        output_dir = output_root
    if render_mode == "full" and len(faces.assets) != 0:
        face_sub = {}
        for value in faces.assets[0].values():
            if value.type.name == "Texture2D":
                sub = value.read()
                if "_sub" in sub.m_Name:
                    face_sub[sub.m_Name] = sub
        for value in faces.assets[0].values():
            if value.type.name == "Texture2D":
                face = value.read()
                if face.m_Name == "0":
                    face0_flag = True
                if ("_sub" in face.m_Name) or (debug and face.m_Name != "1"):
                    continue
                copy = master.copy()
                for canvaslayer in canvases:
                    layer = canvaslayer[1]
                    canvas = canvaslayer[0]
                    if canvas == "face":
                        canvas = face.image.convert("RGBA")
                        # bolisi
                        canvas = canvas.resize(
                            (
                                custom_round((layer["box"][2] - layer["box"][0]) or canvas.width),
                                custom_round((layer["box"][3] - layer["box"][1]) or canvas.height),
                            ),
                            Image.BILINEAR,
                        ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                    # xiaoyue_2
                    elif canvas == "face_sub":
                        if face_sub.get(face.m_Name + "_sub"):
                            canvas = face_sub.get(face.m_Name + "_sub").image.convert("RGBA")
                            canvas = canvas.resize(
                                (
                                    custom_round((layer["box"][2] - layer["box"][0]) or canvas.width),
                                    custom_round((layer["box"][3] - layer["box"][1]) or canvas.height),
                                ),
                            Image.BILINEAR,
                            ).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                        else:
                            continue
                    # changdao_g:hx
                    if layer["rotation"]["z"] != 0:
                        angle_rad = 2 * math.atan2(layer["rotation"]["z"], layer["rotation"]["w"])
                        w, h = canvas.size
                        canvas = canvas.rotate(-math.degrees(angle_rad), expand=True, resample=Image.BILINEAR)
                        new_w, new_h = canvas.size
                        px, py = layer["pivot"]["x"] * w, layer["pivot"]["y"] * h
                        dx, dy = px - w / 2, py - h / 2
                        layer["box"][0] += px - (new_w / 2 + dx * math.cos(angle_rad) - dy * math.sin(angle_rad))
                        layer["box"][1] += py - (new_h / 2 + dx * math.sin(angle_rad) + dy * math.cos(angle_rad))
                    # qiye_4
                    if copy.width < canvas.width + custom_round(layer["box"][0]) or copy.height < canvas.height + custom_round(layer["box"][1]):
                        new_copy = Image.new("RGBA", (max(copy.width, canvas.width + custom_round(layer["box"][0])), max(copy.height, canvas.height + custom_round(layer["box"][1]))))
                        new_copy.alpha_composite(copy, (0, 0))
                        copy = new_copy
                    copy.alpha_composite(canvas, (custom_round(layer["box"][0]), custom_round(layer["box"][1])))
                copy = copy.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                if False:
                    bbox = copy.getbbox()
                    if bbox:
                        copy = copy.crop(bbox)
                copy.save(str(output_dir / f"{filename}.{face.m_Name}.png"))
    elif render_mode == "full":
        print(painting_name, "no face found\n")
        face0_flag = True
    for canvaslayer in canvases:
        layer = canvaslayer[1]
        canvas = canvaslayer[0]
        if canvas == "face" or canvas == "face_sub":
            continue
        if layer["rotation"]["z"] != 0:
            angle_rad = 2 * math.atan2(layer["rotation"]["z"], layer["rotation"]["w"])
            w, h = canvas.size
            canvas = canvas.rotate(-math.degrees(angle_rad), expand=True, resample=Image.BILINEAR)
            new_w, new_h = canvas.size
            px, py = layer["pivot"]["x"] * w, layer["pivot"]["y"] * h
            dx, dy = px - w / 2, py - h / 2
            layer["box"][0] += px - (new_w / 2 + dx * math.cos(angle_rad) - dy * math.sin(angle_rad))
            layer["box"][1] += py - (new_h / 2 + dx * math.sin(angle_rad) + dy * math.cos(angle_rad))
        if master.width < canvas.width + custom_round(layer["box"][0]) or master.height < canvas.height + custom_round(layer["box"][1]):
            new_master = Image.new("RGBA", (max(master.width, canvas.width + custom_round(layer["box"][0])), max(master.height, canvas.height + custom_round(layer["box"][1]))))
            new_master.alpha_composite(master, (0, 0))
            master = new_master
        master.alpha_composite(canvas, (custom_round(layer["box"][0]), custom_round(layer["box"][1])))
    master = master.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if render_mode == "background":
        master.save(str(output_dir / f"{filename}.png"))
    elif face0_flag:
        master.save(str(output_dir / f"{filename}.png"))
    else:
        master.save(str(output_dir / f"{filename}.0.png"))


if __name__ == "__main__":
    parser = ArgumentParser(
        description="Reconstruct Azur Lane painting images from Unity AssetBundles.",
        epilog=(
            "Examples:\n"
            "  python main.py list\n"
            "  python main.py run changfeng_2\n"
            "  python main.py all\n"
            "\n"
            "Input root:\n"
            "  Uses ASSET_BUNDLES_ROOT from .env when set.\n"
            "  Otherwise defaults to ./AssetBundles"
        ),
        formatter_class=RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="print full tracebacks for failures",
    )
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("list", help="print available painting bundle names")
    subparsers.add_parser("all", help="process all paintings and resume from output/all.log")

    run_parser = subparsers.add_parser("run", help="process one painting or all paintings")
    run_parser.add_argument("name", nargs="?", help="painting bundle name, for example changfeng_2")
    run_parser.add_argument("--all", action="store_true", help="process all paintings and resume from output/all.log")

    bg_parser = subparsers.add_parser("bg", help="extract background layers for one painting or all paintings")
    bg_parser.add_argument("name", nargs="?", help="painting bundle name, for example changfeng_2")
    bg_parser.add_argument("--all", action="store_true", help="extract backgrounds for all paintings and resume from output/bg-all.log")

    args = parser.parse_args()

    id_dict = get_id_dict()
    command = args.command or "all"

    try:
        validate_asset_root()
        if command == "list":
            files = list_painting_files()
            log_message(f"found {len(files)} painting bundles in {Path(root, 'painting')}")
            for file in files:
                print(file)
        elif command == "run":
            if args.all:
                run_all_paintings(id_dict, args.debug)
            elif args.name:
                log_message(f"processing {args.name}")
                wrapped(args.name, id_dict, args.debug)
                log_message(f"done {args.name}")
            else:
                fail('The "run" command requires a name or --all.')
        elif command == "bg":
            if args.all:
                run_all_paintings(id_dict, args.debug, log_path=output_root / "bg-all.log", render_mode="background")
            elif args.name:
                log_message(f"extracting background for {args.name}")
                wrapped(args.name, id_dict, args.debug, render_mode="background")
                log_message(f"background done {args.name}")
            else:
                fail('The "bg" command requires a name or --all.')
        elif command == "all":
            run_all_paintings(id_dict, args.debug)
        else:
            fail(f"Unknown command: {command}")
    except Exception as exc:
        if args.debug:
            traceback.print_exc()
        fail(str(exc))
