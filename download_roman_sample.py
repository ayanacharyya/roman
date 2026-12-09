'''
    Filename: download_roman_sample.py
    Notes: Query MAST for a small matched pair (1 direct L2 image + 1 grism L2 image on the same WFI detector) from Roman commissioning dataset CAR-192 (PID 1042) near the Euclid Deep Field North.
    Author : Ayan
    Created: 23-11-26
    Example: run download_roman_sample.py
'''
from header import *

# ----------------------------------------------------------------------------------
def fetch_roman_grism_pair(
    output_dir: Path = Path("/Users/acharyya/Work/astro/roman/roman_data"),
    detector: str = "all",
    direct_filter: str = "F146",
    ndownload = None
) -> list[Path]:
    """
    Download one direct L2 image and one grism L2 image from PID 1042.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    missions = MastMissions(mission="roman")

    # Optional: inspect all searchable Roman metadata columns in MAST
    #print(missions.get_column_list())

    # 1. Query commissioning observations in PID 1042 (CAR-192: EDF-North field)
    #    Note: program_category="COM" is required to include commissioning data.
    obs_table = missions.query_criteria(
        program_category="COM",
        program="1042",
        optical_element=f"{direct_filter},GRISM",
    )
    print(f"Found {len(obs_table)} matching observations in PID 1042.")

    # Separate direct imaging vs. grism exposures (take the most recent ones, corresponding to CAR-192.9 from Nov 30 - Dec 1, 2026)
    direct_obs = obs_table[obs_table["optical_element"] == direct_filter]
    grism_obs = obs_table[obs_table["optical_element"] == "GRISM"]

    if len(direct_obs) == 0 or len(grism_obs) == 0:
        raise RuntimeError(f"Missing {direct_filter} or GRISM exposures in PID 1042 query results.")

    dataset_kwd = missions.get_dataset_kwd()
    if detector == 'all':
        print(f'\nDownloading data products corresponding to ALL detectors..')
        
        if ndownload is None:
            selected_obs = [direct_obs, grism_obs]
        else:
            selected_obs = [direct_obs[-ndownload:], grism_obs[-ndownload:]]
    else:
        print(f'\nDownloading data products for detector {detector}..')
        col = direct_obs[dataset_kwd]
        matched = np.array([(not is_masked) and (detector.lower() in str(val).lower())for val, is_masked in zip(col, np.ma.getmaskarray(col))], dtype=bool)
        direct_selected = direct_obs[matched]
        
        col = grism_obs[dataset_kwd]
        matched = np.array([(not is_masked) and (detector.lower() in str(val).lower())for val, is_masked in zip(col, np.ma.getmaskarray(col))], dtype=bool)
        grism_selected = grism_obs[matched]
        
        if ndownload is None:
            selected_obs = [direct_selected, grism_selected]
        else:
            selected_obs = [direct_selected[-ndownload:], grism_selected[-ndownload:]]

    downloaded_paths: list[Path] = []
    for row in selected_obs:
        dataset_id = row[dataset_kwd]
        elem = row["optical_element"]
        print(f"\nFetching product list for {dataset_id} ({elem})...")

        products = missions.get_unique_product_list(dataset_id)

        # Optional: inspect available product columns on the first dataset
        #print("Product columns:", products.colnames)

        # Filter to Level 2 calibrated rate images (*_cal.asdf) for a single detector
        substring_to_match = f"_cal.asdf"
        mask = [str(fname).endswith(substring_to_match) for fname in products["filename"]]
        target_products = products[mask]

        if len(target_products) == 0:
            print(f"  No {substring_to_match} found for {dataset_id}; skipping.")
            continue

        manifest = missions.download_products(target_products, download_dir=str(output_dir), flat=True)
        for local_file in manifest["Local Path"]:
            downloaded_paths.append(Path(local_file))

    return downloaded_paths

if __name__ == "__main__":
    #files = fetch_roman_grism_pair(detector= "all", direct_filter="F146")
    files = fetch_roman_grism_pair(detector= "WFI01", direct_filter="F146", ndownload=1)
    #files = fetch_roman_grism_pair(detector= "WFI18", direct_filter="F146", ndownload=3)
    print("\nDownloaded files:")
    for f in files:
        print(f"  -> {f} ({f.stat().st_size / 1e6:.1f} MB)")