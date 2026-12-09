'''
    Filename: download_roman_sample.py
    Notes: Query MAST for a small matched pair (1 direct L2 image + 1 grism L2 image on the same WFI detector) from Roman commissioning dataset CAR-192 (PID 1042) near the Euclid Deep Field North.
    Author : Ayan
    Created: 23-11-26
    Example: run download_roman_sample.py
'''
from header import *

def fetch_roman_grism_pair(
    output_dir: Path = Path("./roman_sample_data"),
    detector: str = "WFI01",
    direct_filter: str = "F146",
) -> list[Path]:
    """Download one direct L2 image and one grism L2 image from PID 1042."""
    output_dir.mkdir(parents=True, exist_ok=True)

    missions = MastMissions(mission="roman")

    # Optional: inspect all searchable Roman metadata columns in MAST
    # print(missions.get_column_list())

    # 1. Query commissioning observations in PID 1042 (CAR-192: EDF-North field)
    #    Note: program_category="COM" is required to include commissioning data.
    obs_table = missions.query_criteria(
        program_category="COM",
        program_id="1042",
        optical_element=f"{direct_filter},GRISM",
    )
    print(f"Found {len(obs_table)} matching observations in PID 1042.")

    # Separate direct imaging vs. grism exposures (take the most recent ones,
    # corresponding to CAR-192.9 from Nov 30 - Dec 1, 2026)
    direct_obs = obs_table[obs_table["optical_element"] == direct_filter]
    grism_obs = obs_table[obs_table["optical_element"] == "GRISM"]

    if len(direct_obs) == 0 or len(grism_obs) == 0:
        raise RuntimeError(
            f"Missing {direct_filter} or GRISM exposures in PID 1042 query results."
        )

    selected_obs = [direct_obs[-1], grism_obs[-1]]
    dataset_kwd = missions.get_dataset_kwd()

    downloaded_paths: list[Path] = []
    for row in selected_obs:
        dataset_id = row[dataset_kwd]
        elem = row["optical_element"]
        print(f"\nFetching product list for {dataset_id} ({elem})...")

        products = missions.get_unique_product_list(dataset_id)

        # Filter to Level 2 calibrated rate images (*_cal.asdf) for a single detector
        mask = [
            fname.endswith(f"_{detector}_cal.asdf")
            for fname in products["productFilename"]
        ]
        target_products = products[mask]

        if len(target_products) == 0:
            print(f"  No {detector}_cal.asdf found for {dataset_id}; skipping.")
            continue

        manifest = missions.download_products(
            target_products[:1],
            download_dir=str(output_dir),
            flat=True,  # Save directly into output_dir without deep nested folders
        )
        for local_file in manifest["Local Path"]:
            downloaded_paths.append(Path(local_file))

    return downloaded_paths


if __name__ == "__main__":
    files = fetch_roman_grism_pair()
    print("\nDownloaded files:")
    for f in files:
        print(f"  -> {f} ({f.stat().st_size / 1e6:.1f} MB)")