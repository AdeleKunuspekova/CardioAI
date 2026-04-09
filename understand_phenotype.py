import pandas as pd
from tools.phenotype_tool import PhenotypeTool
from tools.phenotype_profiles import generate_phenotype_profiles
import json

df = pd.read_excel("all_years_data.xlsx")

phenotype = PhenotypeTool().load()
profiles = generate_phenotype_profiles(df, phenotype)

with open("models/phenotype/cluster_profiles.json", "w", encoding="utf-8") as f:
    json.dump(profiles, f, ensure_ascii=False, indent=2)

print(json.dumps(profiles, ensure_ascii=False, indent=2))
