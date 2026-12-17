# roman

**Author:** Ayan Acharyya (`download_ngdeep_pngs.py` initially drafted with Gemini)

Scripts and notebooks for getting started with **Nancy Grace Roman Space Telescope WFI grism data**, and for selecting test galaxies from the **JWST/NIRISS NGDEEP** survey (bright, extended, emission-line galaxies used as test cases for Roman grism analysis, e.g. for GRACE).

What's here:
- downloading a matched pair of Roman **direct + grism L2 images** from the commissioning dataset CAR-192 (PID 1042, near the Euclid Deep Field North) from MAST;
- a tutorial-style notebook exploring Roman ASDF files, data-quality bitmasks, direct vs. dispersed frames, and a first 2D/1D trace extraction;
- downloading NGDEEP Grizli extraction plots/FITS products and selecting galaxies from the NGDEEP catalogue by line S/N, stellar mass and observable redshift range, producing Venn diagrams, one-page galaxy summaries and emission-line maps;
- a helper to check which packages imported by `header.py` are missing from your environment.

## Requirements

The full pinned environment is in `requirements.txt` (Python 3, `numpy`, `pandas`, `astropy`, `astroquery`, `matplotlib`, `roman_datamodels`, `romancal`, `romanisim`, `asdf`, `gwcs`, `photutils`, `GalSim`, `requests`, `beautifulsoup4`, JupyterLab, …):

```bash
pip install -r requirements.txt
```

To check which top-level imports of `header.py` (or any other file) are missing and get a ready-made `pip install` command:

```bash
python check_header_deps.py            # defaults to header.py
python check_header_deps.py util.py
```

Data products are **not tracked** in git (`.gitignore` excludes `roman_sample_data/`, `*.asdf`, `*.fits`, `*.h5`, `*.png`, `*.pdf`, …).

## Contents

| File | Description |
|------|-------------|
| `download_roman_sample.py` | Query MAST (`MastMissions(mission="roman")`) for a small matched pair — one direct L2 image (default filter `F146`) and one grism L2 image on the same WFI detector — from Roman commissioning dataset CAR-192 (PID 1042) near the Euclid Deep Field North, and download them. |
| `explore_roman_grism.ipynb` | Tutorial notebook: key Roman/grism concepts (ASDF vs. FITS), loading the direct + grism ASDF files with `roman_datamodels`, exploring the metadata tree and applied calibration steps, inspecting the `dq` bitmasks and pixel units, side-by-side direct vs. dispersed frames, and mapping sources via `gwcs` to extract a prototype 2D/1D trace. |
| `download_ngdeep_pngs.py` | Download all `.png` files from the password-protected NGDEEP Grizli web directory (in parallel, with retries), organised into subfolders by product type (`full/`, `sed/`, `stack/`, `1d/`, …). Has its own command-line options (below). |
| `explore_ngdeep.py` | Explore the official NGDEEP catalogue and data products to find bright extended galaxies for testing: applies quality cuts, line S/N and stellar-mass cuts, restricts to the redshift range where the required lines are observable in the grism, plots a Venn diagram of the selections, downloads the selected objects' `full.fits` products, and makes one-page summary PDFs and emission-line maps per galaxy. Uses `util.parse_args()`. |
| `check_header_deps.py` | Inspect the top-level imports of a Python file, check which are available in the active environment, map import names to PyPI names, and print a `pip install` command for the missing ones. |
| `header.py` | Imports the packages/modules and declares global variables required for working with Roman data. |
| `util.py` | Generic utility functions (plot styling, file handling, …) and `parse_args()`, the shared argument parser. |
| `requirements.txt` | Pinned Python environment. |

## Command-line options

### `download_ngdeep_pngs.py`

| Option | Default | Description |
|--------|---------|-------------|
| `--url` | NGDEEP epoch2 `v1.2/Extractions_wrefit/` URL | Base URL of the remote directory |
| `--out_dir` | `.../passage_data/v1.0/NGDEEP/plots_v1.2` | Local directory in which to create the subfolders |
| `--username`, `--password` | built-in defaults (or `NGDEEP_USER` / `NGDEEP_PASS`) | Portal credentials |
| `--types` | all | Optional subset of PNG types to download, e.g. `full sed stack` |
| `--recursive` | off | Also crawl subdirectories under the base URL |
| `--workers` | 4 | Number of parallel download threads |
| `--overwrite` | off | Re-download files even if they already exist locally |

### `util.parse_args()` (used by `explore_ngdeep.py`)

`util.parse_args()` is a large, shared parser (inherited from the author's PASSAGE codebase). The options relevant to the scripts here are:

| Option | Default | Description |
|--------|---------|-------------|
| `--input_dir`, `--output_dir` | derived from `--system` | Where the input data reside / where outputs go (NGDEEP products are read from `<input_dir>/NGDEEP/`; plots go to `<output_dir>/plots/`) |
| `--system` | `hd` | Which file system the code is run on; sets default root directories |
| `--drv` | `v1.0` | Data reduction version |
| `--sn_cut_o3`, `--sn_cut_ha`, `--sn_cut_hb` | `None` | Minimum S/N required in [OIII], Hα, Hβ |
| `--sn_cut_all` | `None` | Minimum S/N required in *all* the required lines |
| `--log_mass_cut` | `None` | Only consider galaxies above this log stellar mass |
| `--mag_lim` | `None` | Magnitude limit for target selection |
| `--a_thresh` | 2.4 | Semi-major-axis (pixels) threshold for a good detection |
| `--clobber` | off | Overwrite existing outputs |
| `--silent` | off | Suppress generic print statements |
| `--keep` | off | Keep existing plot windows open |
| `--fontsize` | 15 | Font size of plot labels |
| `--forpaper`, `--fortalk` | off | Format plots for papers / talks |

## Usage examples

```bash
# Get a Roman direct + grism image pair from MAST, then open the notebook
python download_roman_sample.py
jupyter lab explore_roman_grism.ipynb

# Download NGDEEP Grizli plots
python download_ngdeep_pngs.py
python download_ngdeep_pngs.py --recursive --types full sed
python download_ngdeep_pngs.py --url https://web.corral.tacc.utexas.edu/ngdeepinternal/NIRISSData/Grizli_Extractions/epoch2/v1.0/ --out_dir /path/to/NGDEEP/plots_v1.0

# Select NGDEEP test galaxies
python explore_ngdeep.py --sn_cut_o3 3 --sn_cut_ha 10 --sn_cut_hb 2
python explore_ngdeep.py --sn_cut_all 3 --sn_cut_ha 50 --log_mass_cut 10
python explore_ngdeep.py --sn_cut_all 10 --log_mass_cut 10
```
