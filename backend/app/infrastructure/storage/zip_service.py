import os
import shutil
import zipfile
from typing import List


class ZipStorageService:

    @staticmethod
    def extract_zip(zip_file_bytes: bytes, target_dir: str) -> str:
        os.makedirs(target_dir, exist_ok=True)
        temp_zip_path = os.path.join(target_dir, "uploaded_project.zip")

        with open(temp_zip_path, "wb") as f:
            f.write(zip_file_bytes)

        extract_folder = os.path.join(target_dir, "extracted")
        os.makedirs(extract_folder, exist_ok=True)

        with zipfile.ZipFile(temp_zip_path, "r") as zip_ref:
            zip_ref.extractall(extract_folder)

        # Remove temporary zip file
        if os.path.exists(temp_zip_path):
            os.remove(temp_zip_path)

        # If extracted contents are nested in a single root folder, unwrap it
        extracted_items = [os.path.join(extract_folder, i) for i in os.listdir(extract_folder)]
        if len(extracted_items) == 1 and os.path.isdir(extracted_items[0]):
            return extracted_items[0]

        return extract_folder
