
from pathlib import Path
import probeinterface
import pandas as pd


#H:\probeinterface\export_cambridgeneurotech_library.py
def export_all_cn():

    library_folder = Path(r'H:\probeinterface\library')

    manufacturer = 'cambridgeneurotech'
 #   probe_names = probeinterface.list_all_probes()[manufacturer]
    #print(probe_names)

    probe_names = [e.stem for e in (library_folder / manufacturer).glob('**/*.json')]
    print(probe_names)

    contact_xlsx_file = pd.ExcelWriter(Path(r'H:\probeinterface\probe_contacts.xlsx'))
    contour_xlsx_file = pd.ExcelWriter(Path(r'H:\probeinterface\probe_contours.xlsx'))

    for probe_name in probe_names:
        
        probe = probeinterface.get_probe(manufacturer, probe_name, tag=None, force_download=True)
        print(probe)
        #print(probe.to_dataframe())
        try:
            contacts = probe.to_dataframe()
            contacts = contacts.set_index('contact_ids')

            # Add 'z' column after 'y' if it doesn't exist
            if 'z' not in contacts.columns:
                # Get column position of 'y'
                cols = contacts.columns.tolist()
                y_pos = cols.index('y') if 'y' in cols else len(cols) - 1
                # Insert 'z' column with default value 0.0
                contacts.insert(y_pos + 1, 'z', 0.0)

            # Add 'side' column at the end
            if 'side' not in contacts.columns:
                contacts['side'] = ''

            contacts.to_excel(excel_writer=contact_xlsx_file, sheet_name=probe_name)
            polygon_contour = pd.DataFrame(probe.probe_planar_contour, columns=['x', 'y'])
            polygon_contour.to_excel(excel_writer=contour_xlsx_file, sheet_name=probe_name, index=False)
        except:
            print(f"faild on:\n")
            print(probe)
    
    contact_xlsx_file.close()
    contour_xlsx_file.close()




if __name__ == "__main__":
    export_all_cn()