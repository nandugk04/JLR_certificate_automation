import os
import csv
from PIL import Image, ImageDraw, ImageFont
import glob

CSV_FILE_PATH = os.path.join(os.getcwd(), "sample usage.csv")

os.makedirs("certificates", exist_ok=True)
font = ImageFont.truetype("DancingScript-Regular.ttf", 150)
color = "black"

CERTIFICATE_CENTER_X = 1000
TEXT_Y_POSITION = 580

def get_names_from_csv(file_path):
    names = []
    try:
        with open(file_path, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if 'Name' in row:
                    names.append(row['Name'].strip())
        return names
    except FileNotFoundError:
        print(f"ERROR: CSV file not found at {file_path}. Using fallback list instead.")
        return ['Kumaresan K', 'Muhammad Ali', 'John Smith']

name_list = get_names_from_csv(CSV_FILE_PATH)

for index, name in enumerate(name_list):
    certificate_template = Image.open("Sample Silver.png")
    draw = ImageDraw.Draw(certificate_template)
    
    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]
    
    text_x = CERTIFICATE_CENTER_X - (text_width / 2)
    
    final_text_position = (text_x, TEXT_Y_POSITION)
    
    draw.text(
        final_text_position, 
        name, 
        fill=color, 
        font=font
    )
    
    pdf_template = certificate_template.convert("RGB")
    
    pdf_file_name = f"{name}.pdf" 
    
    pdf_path = os.path.join("Generations", pdf_file_name)
    
    pdf_template.save(pdf_path)

    print(f"{index + 1}. certificate generated for {name}")