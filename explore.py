import pandas as pd

def explore_data(filepath):
    # Load the data
    df = pd.read_csv(filepath)
    
    print("--- COLUMN NAMES (Notice the spaces) ---")
    print(list(df.columns))
    
    print("\n--- DATA TYPES ---")
    print(df.dtypes)
    
    print("\n--- MISSING VALUES PER COLUMN ---")
    print(df.isnull().sum())
    
    print("\n--- SEGMENT VALUES (Notice the typos) ---")
    # Find the column that starts with 'segment' and show its values
    segment_col = [col for col in df.columns if col.strip().startswith('segment')][0]
    print(df[segment_col].value_counts(dropna=False))
    
if __name__ == "__main__":
    explore_data("b2b_invoices.csv")