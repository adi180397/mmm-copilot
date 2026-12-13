import pandas as pd


def fill_missing_values(df):
    numeric_cols = df.select_dtypes(include='number').columns
    df[numeric_cols] = df[numeric_cols].fillna(0)
    return df

def clean(df:pd.DataFrame)->pd.DataFrame:
    df=pd.get_dummies(df,columns=['sales_promotion'],dtype=int)
    df=fill_missing_values(df)
    return df
    

    
