import os
import pandas as pd


def generate_file_table(directory, output_file):
    """
    Generate an Excel file listing all files in the given directory and subdirectories
    with their folder paths and filenames.

    :param directory: The root directory to scan for files.
    :param output_file: The path of the Excel file to save the table.
    """
    file_data = []

    # Traverse the directory and collect file paths
    for root, _, files in os.walk(directory):
        for file in files:
            file_data.append({"Folder Path": root, "File Name": file})

    # Create a DataFrame
    df = pd.DataFrame(file_data, columns=["Folder Path", "File Name"])

    # Save to an Excel file
    df.to_excel(output_file, index=False, engine='xlsxwriter')


# Example usage
directory_to_scan = r"C:\Users\jkim36\Deloitte (O365D)\Yu, Young Ju - Project Vertex\02. 실사관리"
# Change to the desired directory path
output_excel_file = r"C:\Users\jkim36\Deloitte (O365D)\file_list.xlsx"
# Change to the desired output path

generate_file_table(directory_to_scan, output_excel_file)