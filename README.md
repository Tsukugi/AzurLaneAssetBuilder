# AzurLaneAssetBuilder

Build reconstructed Azur Lane painting outputs from Unity AssetBundles.

## Requirements

- Python
- The dependencies in `requirements.txt`
- Access to an Azur Lane `AssetBundles` directory

## Setup

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
.\.venv\Scripts\python -m pip install -r requirements.txt
```

Point the project at your asset bundle root with `.env`:

```dotenv
ASSET_BUNDLES_ROOT=G:\path\to\AssetBundles
```

Expected bundle layout:

```text
AssetBundles/
  dependencies
  painting/
  paintingface/
```

Optional metadata files in the repo root:

- `ship_skin_template.json`
- `ship_data_group.json`
- `secretary_special_ship.json`

If present, output filenames can include numeric IDs.

## Commands

List available painting bundle names:

```powershell
python main.py list
```

Process one painting:

```powershell
python main.py run dafeng
```

Process all paintings:

```powershell
python main.py all
```

Equivalent explicit batch form:

```powershell
python main.py run --all
```

Extract background layers for one painting:

```powershell
python main.py bg dafeng
```

Extract background layers for all paintings:

```powershell
python main.py bg --all
```

Print tracebacks for failures:

```powershell
python main.py --debug run dafeng
```

Running without a subcommand defaults to the resumable full batch:

```powershell
python main.py
```

## What To Expect

- Reconstructed painting images are written to `output/`
- Background-only extracts are written to `output/bg/`
- Full batch status is written to `output/all.log`
- Background batch status is written to `output/bg-all.log`

Batch behavior:

- `all` and `run --all` resume from `output/all.log`
- `bg --all` resumes from `output/bg-all.log`
- Entries already marked `OK` are skipped on later runs
- Failed entries continue to the next item instead of stopping the batch

## Common Issues

`No Unity assets were loaded from "...\\dependencies"`

- `ASSET_BUNDLES_ROOT` is wrong, or
- the `dependencies` file is missing or invalid

`missing texture file`

- the main painting bundle was found
- one or more related texture bundles are missing or named differently than expected
