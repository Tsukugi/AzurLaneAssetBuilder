# Usage

This document covers how to run the project against Azur Lane asset bundles.

## Prerequisites

- Python environment set up for this repo
- Access to an Azur Lane `AssetBundles` directory
- A local `.env` file if the bundles are not stored under this repo

## Asset Bundle Location

The script reads the bundle root from:

- `ASSET_BUNDLES_ROOT` in `.env`, if present
- otherwise `AssetBundles` under the project root

Example `.env`:

```dotenv
ASSET_BUNDLES_ROOT=G:\dev\Tirpitz\DownloadedAppData\com.YoStarEN.AzurLane\sdcard\Android\data\com.YoStarEN.AzurLane\files\AssetBundles
```

Expected structure under that bundle root:

```text
AssetBundles/
  dependencies
  painting/
    changfeng_2
    changfeng_2_tex
    changfeng_2_rw_tex
    changfeng_2_bj_tex
  paintingface/
    changfeng_2
```

## Setup

From the repo root:

```powershell
.\.venv\Scripts\Activate.ps1
```

If the virtual environment does not exist yet:

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

## Commands

List available painting bundle names:

```powershell
python main.py list
```

Process a single painting:

```powershell
python main.py run changfeng_2
```

Process all paintings explicitly through the `run` command:

```powershell
python main.py run --all
```

Extract only the background layer(s) for a single painting:

```powershell
python main.py bg changfeng_2
```

Extract backgrounds for all paintings:

```powershell
python main.py bg --all
```

Process all paintings:

```powershell
python main.py all
```

Run the resumable batch with no subcommand:

```powershell
python main.py
```

Show traceback details for a single failing entry:

```powershell
python main.py --debug run changfeng_2
```

## Batch Behavior

`python main.py all` is resumable.

It writes status lines to `output/all.log`:

- `OK <name>` for successful entries
- `FAIL <name>: <error>` for failed entries

If you run `all` again:

- the script reads `output/all.log` if it exists
- skips entries already marked `OK`
- retries failed or not-yet-run entries
- prints per-entry progress to the console while it runs

## Output

Generated PNG files are written to:

```text
output/
```

Background-only extracts are written to:

```text
output/bg/
```

Background batch status is written to:

```text
output/bg-all.log
```

Batch status is written to:

```text
output/all.log
```

If the optional metadata files are present in the repo root, output filenames may include numeric IDs:

- `ship_skin_template.json`
- `ship_data_group.json`
- `secretary_special_ship.json`

## Common Problems

`No Unity assets were loaded from "AssetBundles\\dependencies"`

- `ASSET_BUNDLES_ROOT` is wrong, or
- the `dependencies` file is missing or invalid

`missing texture file`

- the main painting bundle was found
- one or more related texture bundles are missing or named differently than expected

No output after `python main.py`

- confirm the `painting/` directory exists under the configured asset bundle root
- run `python main.py list` to verify the script can see bundle names

Need more detail for a single failure

- rerun with `python main.py --debug run <name>` to print the traceback

## Related Documentation

- Implementation details: [reconstruction-pipeline.md](/G:/dev/AzurLanePainting/docs/reconstruction-pipeline.md)
