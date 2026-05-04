# ========================================
# excel_manager.py
# ========================================
import pandas as pd
from config import Config

class ExcelManager:
    def __init__(self):
        self.file_path = Config.EXCEL_FILE
        print(f"Excel manager initialized with file: {self.file_path}")
        
    def read_contacts(self):
        """Read contacts from Excel file"""
        try:
            df = pd.read_excel(self.file_path)
            print(f"Successfully read {len(df)} contacts from Excel")
            return df
        except Exception as e:
            print(f"Error reading Excel file: {str(e)}")
            return None
    
    def update_status(self, index, status, actual_recipient=None):
        """Update contact status in Excel with clear recipient info"""
        try:
            df = pd.read_excel(self.file_path)
            
            # Update status
            df.loc[index, 'Status'] = status
            
            # Update who actually received the call
            if actual_recipient:
                df.loc[index, 'Actual_Recipient'] = actual_recipient
            
            # Save the file
            df.to_excel(self.file_path, index=False)
            
            print(f"Updated row {index}: Status = {status}")
            if actual_recipient:
                print(f"Updated row {index}: Actual Recipient = {actual_recipient}")
            
        except PermissionError:
            print("Cannot update Excel file - close Microsoft Excel and try again")
        except Exception as e:
            print(f"Error updating Excel: {str(e)}")