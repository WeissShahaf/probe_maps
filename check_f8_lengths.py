import pandas as pd

excel_file = r'H:\Gdrive\rentAspike\My Drive\probeinterface\probe_maps\probe_maps\probe_contours.xlsx'

for variant in ['ASSY-325D-F8-0', 'ASSY-325D-F8-1', 'ASSY-325D-F8-2']:
    df = pd.read_excel(excel_file, sheet_name=variant)
    print(f'\n{variant}:')
    print(f'  Columns: {df.columns.tolist()}')
    if 'shank_length_mm' in df.columns:
        print(f'  Shank length: {df["shank_length_mm"].unique()[0]} mm')
    else:
        print('  No shank_length_mm column!')
