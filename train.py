import pandas as pd
from tools.phenotype_tool import PhenotypeTool
from tools.hypertensia_tool import HypertensiaTool

df = pd.read_excel("all_years_data.xlsx")

PhenotypeTool().fit(df).save()
HypertensiaTool().fit(df).save()
