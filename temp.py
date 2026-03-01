from pathlib import Path
import pandas as pd

base_dir = Path.cwd()  # D:\MOHERI_OMAN\Final_Student_Project\bimanic
target_path = base_dir.parent / 'School_Project' / 'temp'

file_path = target_path / 'final_student_details.json'
twelve_predicted_marks=pd.read_json(file_path, orient="records")
twelve_predicted_marks.columns = [col.replace(" ", "_") for col in twelve_predicted_marks.columns]
twelve_only = twelve_predicted_marks[twelve_predicted_marks["GreadeName"] == "twelve"]
predicted = twelve_only.iloc[0].to_dict()




