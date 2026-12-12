from datasets import load_dataset
from pathlib import Path
import base64

# Load CUAD dataset
dataset = load_dataset(
    "dvgodoy/CUAD_v1_Contract_Understanding_PDF"
)

# Access training records
train_data = dataset["train"]

# Create output directory
output_path = Path("data/raw")
output_path.mkdir(parents=True, exist_ok=True)

# Extract first 5 PDF files
for record in train_data.select(range(5)):

    filename = record["file_name"]
    pdf_data = record["pdf_bytes_base64"]

    # Decode Base64 content
    pdf_bytes = base64.b64decode(pdf_data)

    # Save PDF
    file_path = output_path / filename

    file_path.write_bytes(pdf_bytes)

    print("Saved:", filename)