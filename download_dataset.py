
from datasets import load_dataset

dataset = load_dataset(
    "dvgodoy/CUAD_v1_Contract_Understanding_PDF"
)

print(dataset)
print(dataset["train"].column_names)