import pandas as pd
import numpy as np

class DataCleaningPipeline:
    def __init__(self, filepath):
        self.filepath = filepath
        self.df = None
        self.cleaning_log = []

    def log(self, message):
        """Helper to track every decision made."""
        self.cleaning_log.append(message)
        print(f"✅ {message}")

    def load_data(self):
        """Step 1: Load and clean column names."""
        self.df = pd.read_csv(self.filepath)
        
        # 1. Clean column names (strip spaces, lowercase)
        original_cols = list(self.df.columns)
        self.df.columns = self.df.columns.str.strip().str.lower()
        self.log(f"Stripped whitespace from {len(original_cols)} column names.")
        
        # 2. Handle the 'customer' column specifically (it had massive spaces)
        if 'customer' in self.df.columns:
            self.df['customer'] = self.df['customer'].str.strip()
        
        return self

    def fix_dates(self):
        """Step 2: Standardize all date formats."""
        date_cols = ['order_date', 'ship_date']
        for col in date_cols:
            # Use 'mixed' to handle ISO, MM/DD/YYYY, DD/MM/YYYY, etc.
            self.df[col] = pd.to_datetime(self.df[col], format='mixed', dayfirst=False)
        self.log(f"Parsed {date_cols} into standardized datetime objects.")
        return self

    def fix_typos(self):
        """Step 3: Fix text typos and formatting inconsistencies."""
        # Fix Segment typos (esgA, sgeA, seAg -> segA)
        segment_mapping = {
            'esga': 'segA', 'sgea': 'segA', 'seag': 'segA',
            'segb': 'segB', 'segc': 'segC', 'segd': 'segD'
        }
        self.df['segment'] = self.df['segment'].str.lower().str.strip().replace(segment_mapping)
        
        # Fix Category typos (copy apper -> copy paper)
        self.df['category'] = self.df['category'].str.lower().str.strip()
        self.df['category'] = self.df['category'].replace({'copy apper': 'copy paper'})
        
        # Fix Customer Name typos (only fixing the known ones)
        customer_fixes = {
            'sleek cleanesr of valleyville': 'sleek cleaners of valleyville',
            'spotless wholesalers of mountprot': 'spotless wholesalers of mountport',
            'bright janitors of grantieburg': 'bright janitors of graniteburg',
            'fresh providers ofm ountcrest': 'fresh providers of mountcrest'
        }
        self.df['customer'] = self.df['customer'].str.lower().str.strip().replace(customer_fixes)
        
        # Fix Product Name typos
        product_fixes = {
            'dazzling bahtroom tissue': 'dazzling bathroom tissue',
            'dazzling saintizers of canyonwood': 'dazzling sanitizers of canyonwood'
        }
        self.df['product'] = self.df['product'].str.lower().str.strip().replace(product_fixes)
        
        self.log("Fixed typos in segment, category, customer, and product columns.")
        return self

    def handle_missing_values(self):
        """Step 4: Impute or drop missing values based on business logic."""
        
        # A. Impute missing Quantity based on Revenue and Unit Price
        # If Revenue = Qty * Price, then Qty = Revenue / Price
        missing_qty = self.df['quantity'].isnull() & self.df['revenue'].notnull() & self.df['unit_price'].notnull()
        self.df.loc[missing_qty, 'quantity'] = self.df.loc[missing_qty, 'revenue'] / self.df.loc[missing_qty, 'unit_price']
        self.log(f"Imputed {missing_qty.sum()} missing quantities using Revenue / Unit Price.")

        # B. Impute missing Revenue based on Quantity and Unit Price
        missing_rev = self.df['revenue'].isnull() & self.df['quantity'].notnull() & self.df['unit_price'].notnull()
        self.df.loc[missing_rev, 'revenue'] = self.df.loc[missing_rev, 'quantity'] * self.df.loc[missing_rev, 'unit_price']
        self.log(f"Imputed {missing_rev.sum()} missing revenues using Quantity * Unit Price.")

        # C. Impute missing Cost based on Revenue and Margin (Cost = Revenue - Margin)
        missing_cost = self.df['cost'].isnull() & self.df['revenue'].notnull() & self.df['margin'].notnull()
        self.df.loc[missing_cost, 'cost'] = self.df.loc[missing_cost, 'revenue'] - self.df.loc[missing_cost, 'margin']
        self.log(f"Imputed {missing_cost.sum()} missing costs using Revenue - Margin.")

        # D. Fill missing Segment with the mode (most common) for that product category
        self.df['segment'] = self.df.groupby('category')['segment'].transform(lambda x: x.fillna(x.mode()[0] if not x.mode().empty else 'segA'))
        self.log("Filled missing segments based on the most common segment for that category.")

        # E. Drop rows where we cannot salvage the product name or customer ID
        # (If both product name and ID are missing, it's junk data)
        junk_rows = self.df['product'].isnull() & self.df['product_id'].isnull()
        self.df = self.df[~junk_rows]
        self.log(f"Dropped {junk_rows.sum()} completely empty product rows.")

        return self

    def validate_data(self):
        """Step 5: Final sanity checks."""
        # Check for negative quantities or prices
        negatives = (self.df['quantity'] < 0) | (self.df['unit_price'] < 0)
        if negatives.any():
            self.log(f"⚠️ Found {negatives.sum()} rows with negative quantities/prices. Removing them.")
            self.df = self.df[~negatives]
        
        # Final summary
        self.log(f"Data cleaning complete. Final shape: {self.df.shape}")
        return self

    def get_clean_data(self):
        """Return the cleaned dataframe and the log."""
        return self.df, self.cleaning_log

# --- Execution ---
if __name__ == "__main__":
    pipeline = DataCleaningPipeline("b2b_invoices.csv")
    
    clean_df, logs = (pipeline
                      .load_data()
                      .fix_dates()
                      .fix_typos()
                      .handle_missing_values()
                      .validate_data()
                      .get_clean_data())
    
    # Save the cleaned data
    clean_df.to_csv("b2b_invoices_cleaned.csv", index=False)
    
    print("\n--- CLEANING LOG ---")
    for log in logs:
        print(f"• {log}")