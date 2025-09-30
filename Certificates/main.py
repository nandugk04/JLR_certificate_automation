import csv
import os
from datetime import datetime
# Import necessary libraries for image/PDF certificate generation
from PIL import Image, ImageDraw, ImageFont 

# --- Configuration ---
CSV_FILE_PATH = "sample usage.csv"
OUTPUT_DIR = "Generations"

# Benchmarks for per-night usage
BENCHMARK_WATER_L_PER_NIGHT = 400
BENCHMARK_ENERGY_KWH_PER_NIGHT = 15

# Certificate Templates (These files must exist in your directory)
GOLD_TEMPLATE_PATH = "Sample Gold.png"
SILVER_TEMPLATE_PATH = "Sample Silver.png"
BRONZE_TEMPLATE_PATH = "Sample Bronze.png"

# PIL Settings (Adjust based on your font and template)
# Font must be available on your system or in the same directory.
try:
    # Attempt to load the specific font requested, or fallback to a default
    font = ImageFont.truetype("DancingScript-Regular.ttf", 150)
except IOError:
    # Fallback if the specific font is not found (might affect text size/positioning)
    print("Warning: 'DancingScript-Regular.ttf' not found. Using default font.")
    font = ImageFont.load_default() 
    
color = "black"
CERTIFICATE_CENTER_X = 1000
TEXT_Y_POSITION = 580

# --- Core Logic Functions ---

def determine_tier(water_per_night, energy_per_night):
    """Determines the sustainability tier based on usage compared to benchmarks."""
    
    # --- Tier Thresholds ---
    # Gold: Water <= 85% AND Energy <= 90%
    water_target_gold = water_per_night <= BENCHMARK_WATER_L_PER_NIGHT * 0.85
    energy_target_gold = energy_per_night <= BENCHMARK_ENERGY_KWH_PER_NIGHT * 0.90
    
    # Silver: Water <= 90% AND Energy <= 95%
    water_target_silver = water_per_night <= BENCHMARK_WATER_L_PER_NIGHT * 0.90
    energy_target_silver = energy_per_night <= BENCHMARK_ENERGY_KWH_PER_NIGHT * 0.95
    
    # Bronze: Water <= 95% OR Energy <= 95%
    water_target_bronze = water_per_night <= BENCHMARK_WATER_L_PER_NIGHT * 0.95 
    energy_target_bronze = energy_per_night <= BENCHMARK_ENERGY_KWH_PER_NIGHT * 0.95

    # Check tiers from highest to lowest
    if water_target_gold and energy_target_gold:
        return "Gold - Eco Champion"
    elif water_target_silver and energy_target_silver:
        return "Silver - Resource Saver"
    elif water_target_bronze or energy_target_bronze:
        return "Bronze - Green Contributor"
    else:
        return "None"

def _generate_pdf_certificate(record, tier, template_path, water_savings, energy_savings, title_message):
    """
    Generates the PDF certificate using PIL for a specific guest and tier.
    This function contains the image/drawing logic originally intended for gold.py, silver.py, and bronze.py.
    """
    cert_id = f"CERT-{record['Guest ID']}-{datetime.now().strftime('%Y%m%d%H%M')}"
    name = record['Name']
    tier_word = tier.split(' ')[0]

    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    try:
        certificate_template = Image.open(template_path)
    except FileNotFoundError:
        print(f"ERROR: Certificate template '{template_path}' not found. Falling back to text file.")
        # Fallback for error handling
        filename = f"certificate_{record['Guest ID']}_{tier_word}_FALLBACK.txt"
        with open(os.path.join(OUTPUT_DIR, filename), 'w') as f:
            f.write(f"PDF generation failed. Guest: {name}. Tier: {tier}. Template not found at {template_path}")
        return cert_id, filename

    draw = ImageDraw.Draw(certificate_template)
    
    # Calculate text position for centering
    # Using draw.textbbox is the robust way to measure text for centering
    bbox = draw.textbbox((0, 0), name, font=font)
    text_width = bbox[2] - bbox[0]
    text_x = CERTIFICATE_CENTER_X - (text_width / 2)
    final_text_position = (text_x, TEXT_Y_POSITION)
    
    # Draw name on image
    draw.text(
        final_text_position, 
        name, 
        fill=color, 
        font=font
    )
    
    # Convert and save as PDF
    pdf_template = certificate_template.convert("RGB")
    pdf_file_name = f"certificate_{record['Guest ID']}_{tier_word}.pdf" 
    pdf_path = os.path.join(OUTPUT_DIR, pdf_file_name)
    
    pdf_template.save(pdf_path)

    # Generate a summary text file for console output reference
    text_file_name = f"summary_{record['Guest ID']}_{tier_word}.txt"
    certificate_content = f"""
*** E-Certificate Summary: {tier} Tier Recognition ***
Date Issued: {datetime.now().strftime('%Y-%m-%d')}
Guest: {name} ({record['Guest ID']})
Achievement Details (vs. Benchmark):
- Water Usage: {record['Water/Night (L)']:.1f} L/Night (Savings: {water_savings:.1f}%)
- Energy Usage: {record['Energy/Night (kWh)']:.1f} kWh/Night (Savings: {energy_savings:.1f}%)
Verification ID: {cert_id}
"""
    with open(os.path.join(OUTPUT_DIR, text_file_name), 'w') as f:
        f.write(certificate_content)
        
    return cert_id, pdf_path

# --- CODE PATH 1: GOLD TIER (Implied gold.py logic incorporated) ---
def generate_gold_certificate(record, water_savings, energy_savings):
    """Generates the PDF certificate for Gold Tier (Eco Champion)."""
    title_message = "Thank you for demonstrating EXCEPTIONAL resource efficiency during your stay."
    tier_name = "Gold - Eco Champion"
    print(f"-> Generating Gold Certificate (PDF) for {record['Name']}...")
    # Calls the central PDF generation function with the Gold template path
    return _generate_pdf_certificate(record, tier_name, GOLD_TEMPLATE_PATH, water_savings, energy_savings, title_message)

# --- CODE PATH 2: SILVER TIER (Implied silver.py logic incorporated) ---
def generate_silver_certificate(record, water_savings, energy_savings):
    """Generates the PDF certificate for Silver Tier (Resource Saver)."""
    title_message = "Thank you for demonstrating significant resource efficiency during your stay."
    tier_name = "Silver - Resource Saver"
    print(f"-> Generating Silver Certificate (PDF) for {record['Name']}...")
    # Calls the central PDF generation function with the Silver template path
    return _generate_pdf_certificate(record, tier_name, SILVER_TEMPLATE_PATH, water_savings, energy_savings, title_message)

# --- CODE PATH 3: BRONZE TIER (Implied bronze.py logic incorporated) ---
def generate_bronze_certificate(record, water_savings, energy_savings):
    """Generates the PDF certificate for Bronze Tier (Green Contributor)."""
    title_message = "Thank you for contributing to resource efficiency during your stay."
    tier_name = "Bronze - Green Contributor"
    print(f"-> Generating Bronze Certificate (PDF) for {record['Name']}...")
    # Calls the central PDF generation function with the Bronze template path
    return _generate_pdf_certificate(record, tier_name, BRONZE_TEMPLATE_PATH, water_savings, energy_savings, title_message)

# --- CODE PATH 4: NO CERTIFICATE ---
def handle_no_certificate(record):
    """Handles the case where no certificate is awarded."""
    print(f"-> No certificate awarded for {record['Name']} (High Usage).")
    return "N/A", "N/A"

def process_guest_data():
    """Reads guest data, calculates tier, and executes the appropriate code path."""
    if not os.path.exists(CSV_FILE_PATH):
        print(f"ERROR: The file was not found. Please ensure '{CSV_FILE_PATH}' is in the current directory.")
        return []

    try:
        with open(CSV_FILE_PATH, mode='r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            processed_results = []
            
            for row in reader:
                # 1. Data Sanitization and Calculation
                try:
                    # FIX: Updated column names to match 'sample usage.csv' headers exactly
                    duration = int(row.get('Stay (Nights)', 0))
                    total_water = float(row.get('Total Water (L)', 0.0))
                    total_energy = float(row.get('Total Energy (kWh)', 0.0))
                    # Add Name and Guest ID checks
                    if not row.get('Name') or not row.get('Guest ID'):
                         print(f"Skipping record due to missing Name or Guest ID.")
                         continue
                except ValueError:
                    print(f"Skipping record due to invalid data: {row.get('Guest ID', 'N/A')}")
                    continue
                
                if duration == 0:
                    print(f"Skipping record for {row.get('Guest ID', 'N/A')} as stay duration is 0.")
                    continue

                water_per_night = total_water / duration
                energy_per_night = total_energy / duration
                
                tier = determine_tier(water_per_night, energy_per_night)
                
                # Calculate savings relative to the *benchmark* for reporting
                water_savings = ((BENCHMARK_WATER_L_PER_NIGHT - water_per_night) / BENCHMARK_WATER_L_PER_NIGHT) * 100
                energy_savings = ((BENCHMARK_ENERGY_KWH_PER_NIGHT - energy_per_night) / BENCHMARK_ENERGY_KWH_PER_NIGHT) * 100
                
                # Update row data
                row['Water/Night (L)'] = water_per_night
                row['Energy/Night (kWh)'] = energy_per_night
                row['Certificate Tier'] = tier

                # 2. Execute one of the code paths based on tier
                cert_id, filename = "N/A", "N/A" # Initialize
                
                if "Gold" in tier:
                    # Executes Gold Certificate Path (Implied gold.py)
                    cert_id, filename = generate_gold_certificate(row, water_savings, energy_savings)
                elif "Silver" in tier:
                    # Executes Silver Certificate Path (Implied silver.py)
                    cert_id, filename = generate_silver_certificate(row, water_savings, energy_savings)
                elif "Bronze" in tier:
                    # Executes Bronze Certificate Path (Implied bronze.py)
                    cert_id, filename = generate_bronze_certificate(row, water_savings, energy_savings)
                else:
                    # Executes No Certificate Path
                    cert_id, filename = handle_no_certificate(row)
                
                # Note: 'filename' now holds the path to the generated PDF
                row['Certificate File'] = filename
                row['Certificate ID'] = cert_id
                
                processed_results.append(row)
                
            return processed_results

    except Exception as e:
        print(f"An unexpected error occurred during file processing: {e}")
        return []

if __name__ == "__main__":
    print(f"Starting Certificate Processing. Output will be saved to the '{OUTPUT_DIR}/' directory.")
    results = process_guest_data()
    
    if results:
        print("\n--- Final Processing Summary ---")
        for guest in results:
            # Safely retrieve and format usage data
            water_out = f"{guest.get('Water/Night (L)', 0):.1f}"
            energy_out = f"{guest.get('Energy/Night (kWh)', 0):.1f}"
            
            print(f"Guest: {guest['Name']:<15} | Water/Night: {water_out:<5}L | Energy/Night: {energy_out:<5}kWh | Tier: {guest['Certificate Tier']:<25}")
            if guest['Certificate Tier'] != "None":
                print(f"    -> File: {guest['Certificate File']}")
                print("-" * 50)
    else:
        print("No results processed.")
