from mmm_copilot.data.loader import DataLoader
from mmm_copilot.data.clean import clean

from mmm_copilot.data.config import load_config,ROOT

conf=load_config()

df=DataLoader(ROOT/conf['data']['path'],
           date_col=conf['date_col'],
           date_format='%d-%m-%Y',
           required_cols=conf['columns']
           
).load()

df_cleaned=clean(df)

out_dir = ROOT / "data" / "processed"
out_dir.mkdir(parents=True, exist_ok=True)

df_cleaned.to_parquet(out_dir / "mmm_clean.parquet", index=False)