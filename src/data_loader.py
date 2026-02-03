import pandas as pd
import numpy as np
from pathlib import Path

class AgriculturalDataLoader:
    """Load and preprocess World Bank agricultural datasets"""
    
    def __init__(self, data_dir='data/raw'):
        self.data_dir = Path(data_dir)
        self.datasets = {}
        
    def load_all_datasets(self):
        """Load all four agricultural datasets"""
        
        # Define dataset mappings
        files = {
            'land_area_km2': 'API_AG.LND.AGRI.K2_DS2_en_csv_v2_1944.csv',
            'land_percent': 'API_AG.LND.AGRI.ZS_DS2_en_csv_v2_3002.csv',
            'irrigation_percent': 'API_AG.LND.IRIG.AG.ZS_DS2_en_csv_v2_4055.csv',
            'agr_gdp_percent': 'API_NV.AGR.TOTL.ZS_DS2_en_csv_v2_187.csv'
        }
        
        for key, filename in files.items():
            filepath = self.data_dir / filename
            print(f"Loading {key}...")
            self.datasets[key] = self._load_worldbank_csv(filepath)
            
        return self.datasets
    
    def _load_worldbank_csv(self, filepath):
        """Load World Bank CSV format (skip first 4 rows)"""
        df = pd.read_csv(filepath, skiprows=4)
        return df
    
    def transform_to_long_format(self, df, value_name):
        """Transform wide format to long format for time series analysis"""
        
        # Keep country info columns
        id_cols = ['Country Name', 'Country Code', 'Indicator Name', 'Indicator Code']
        
        # Get year columns (should be from 1960 onwards)
        year_cols = [col for col in df.columns if col not in id_cols and col != 'Unnamed: 67']
        
        # Melt to long format
        df_long = pd.melt(
            df,
            id_vars=id_cols,
            value_vars=year_cols,
            var_name='Year',
            value_name=value_name
        )
        
        # Convert year to integer
        df_long['Year'] = pd.to_numeric(df_long['Year'], errors='coerce')
        
        # Remove rows with missing values
        df_long = df_long.dropna(subset=['Year', value_name])
        
        return df_long
    
    def merge_all_datasets(self):
        """Merge all datasets into one master dataframe"""
        
        if not self.datasets:
            self.load_all_datasets()
        
        # Transform each dataset to long format
        dfs = []
        for key, df in self.datasets.items():
            value_col = key.replace('_', ' ').title()
            df_long = self.transform_to_long_format(df, value_col)
            df_long = df_long[['Country Name', 'Country Code', 'Year', value_col]]
            dfs.append(df_long)
        
        # Merge all datasets
        master_df = dfs[0]
        for df in dfs[1:]:
            master_df = master_df.merge(
                df,
                on=['Country Name', 'Country Code', 'Year'],
                how='outer'
            )
        
        print(f"\nMerged dataset shape: {master_df.shape}")
        print(f"Countries: {master_df['Country Name'].nunique()}")
        print(f"Year range: {master_df['Year'].min():.0f} - {master_df['Year'].max():.0f}")
        
        return master_df
    
    def save_processed_data(self, df, filename='processed_agricultural_data.csv'):
        """Save processed data"""
        output_path = Path('data/processed') / filename
        df.to_csv(output_path, index=False)
        print(f"\nSaved to: {output_path}")
        return output_path

# Test the loader
if __name__ == "__main__":
    loader = AgriculturalDataLoader()
    master_df = loader.merge_all_datasets()
    
    # Display sample
    print("\nSample data:")
    print(master_df.head(10))
    
    # Save
    loader.save_processed_data(master_df)