import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

def format_excel(file_path):
    """Applique une mise en forme professionnelle au fichier Excel"""
    wb = load_workbook(file_path)
    ws = wb.active

    # Style pour l'en-tête
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)

    # Style pour les cellules
    cell_border = Border(
        left=Side(style='thin', color='D3D3D3'),
        right=Side(style='thin', color='D3D3D3'),
        top=Side(style='thin', color='D3D3D3'),
        bottom=Side(style='thin', color='D3D3D3')
    )

    # Appliquer le style à l'en-tête
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
        cell.border = cell_border

    # Appliquer les bordures et alignement aux données
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
        for cell in row:
            cell.border = cell_border
            cell.alignment = Alignment(horizontal='left', vertical='center')

    # Ajuster la largeur des colonnes automatiquement
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)

        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass

        adjusted_width = min(max_length + 2, 50)  # Limite à 50 pour éviter des colonnes trop larges
        ws.column_dimensions[column_letter].width = adjusted_width

    # Figer la première ligne (en-tête)
    ws.freeze_panes = 'A2'

    wb.save(file_path)
    print(f"[OK] Fichier formate : {file_path}")

def convert_csv_to_excel(csv_file, excel_file):
    """Convertit un fichier CSV en Excel avec mise en forme"""
    try:
        # Lire le CSV
        df = pd.read_csv(csv_file)

        # Créer le fichier Excel
        df.to_excel(excel_file, index=False, sheet_name='Donnees')

        # Appliquer la mise en forme
        format_excel(excel_file)

        print(f"[OK] Conversion reussie : {csv_file} -> {excel_file}")
        print(f"  Nombre de lignes : {len(df)}")
        print(f"  Nombre de colonnes : {len(df.columns)}\n")

    except Exception as e:
        print(f"[ERREUR] Erreur lors de la conversion de {csv_file} : {str(e)}\n")

# Conversion des 3 fichiers CSV vers Excel
print("=== CONVERSION CSV vers EXCEL ===\n")

convert_csv_to_excel(
    'trafic_abidjan.csv',
    'trafic_abidjan.xlsx'
)

convert_csv_to_excel(
    'demande_passager.csv',
    'demande_passager.xlsx'
)

convert_csv_to_excel(
    'optimisation_bus.csv',
    'optimisation_bus.xlsx'
)

print("=== CONVERSION TERMINEE ===")
print("\nFichiers Excel crees avec succes!")
print("- trafic_abidjan.xlsx")
print("- demande_passager.xlsx")
print("- optimisation_bus.xlsx")
