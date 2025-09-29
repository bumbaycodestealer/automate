#filepicker.py

import pandas as pd

class ExcelSheet:
    def process_excel_file(self, file_path, sheet_name=0):
        """
        Read an Excel file and return its contents as a pandas DataFrame.

        Parameters:
        file_path (str): Path to the Excel file
        sheet_name (str or int): Sheet to read. Default is 0 (first sheet)

        Returns:
        pandas.DataFrame: DataFrame containing the Excel data
        """
        try:
            # Read the Excel file
            df = pd.read_excel(
                file_path,
                sheet_name=sheet_name,
                na_values=['NA', 'N/A', ''],  # Handle common NA values
                keep_default_na=True
            )

            # Basic data cleaning
            df = df.replace({'NULL': None})

            # Optional: Remove any completely empty rows and columns
            df = df.dropna(how='all')
            df = df.dropna(axis=1, how='all')

            return df

        except Exception as e:
            print(f"Error reading Excel file: {str(e)}")
            return None