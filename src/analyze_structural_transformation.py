# File: analyze_structural_transformation.py (in ROOT folder)

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class StructuralTransformationAnalyzer:
    """
    Analyze agricultural structural transformation patterns
    Based on development economics framework
    """
    
    def __init__(self, data_path='data/processed/processed_agricultural_data.csv'):
        self.df = pd.read_csv(data_path)
        self.country_trends = None
        self.sti_series = None
        
    def calculate_trends(self, window_years=10):
        """
        Calculate trends in agricultural GDP % and Land %
        over recent period for each country
        """
        print("Calculating structural transformation trends...")
        
        # Get most recent data (last N years)
        recent_years = self.df['Year'].max() - window_years
        recent_data = self.df[self.df['Year'] >= recent_years].copy()
        
        trends = []
        
        for country in recent_data['Country Name'].unique():
            country_data = recent_data[recent_data['Country Name'] == country].copy()
            
            # Need at least 5 years of data
            if len(country_data) < 5:
                continue
            
            # Sort by year
            country_data = country_data.sort_values('Year')
            
            # Calculate trends using linear regression
            X = country_data['Year'].values
            y_gdp = country_data['Agr Gdp Percent'].values
            y_land = country_data['Land Percent'].values
            
            # Remove NaN
            mask_gdp = ~np.isnan(y_gdp)
            mask_land = ~np.isnan(y_land)
            
            if mask_gdp.sum() >= 3:
                # GDP trend
                slope_gdp, _, _, pval_gdp, _ = stats.linregress(
                    X[mask_gdp], y_gdp[mask_gdp]
                )
                gdp_trend = '↓' if slope_gdp < -0.1 else ('↑' if slope_gdp > 0.1 else '≈')
            else:
                slope_gdp = np.nan
                pval_gdp = 1.0
                gdp_trend = '?'
            
            if mask_land.sum() >= 3:
                # Land trend
                slope_land, _, _, pval_land, _ = stats.linregress(
                    X[mask_land], y_land[mask_land]
                )
                land_trend = '↓' if slope_land < -0.05 else ('↑' if slope_land > 0.05 else '≈')
            else:
                slope_land = np.nan
                pval_land = 1.0
                land_trend = '?'
            
            # Classify pattern
            pattern = self._classify_pattern(gdp_trend, land_trend)
            
            trends.append({
                'Country Name': country,
                'GDP_Trend_Slope': slope_gdp,
                'GDP_Trend_Direction': gdp_trend,
                'GDP_Trend_pval': pval_gdp,
                'Land_Trend_Slope': slope_land,
                'Land_Trend_Direction': land_trend,
                'Land_Trend_pval': pval_land,
                'Transformation_Pattern': pattern,
                'Recent_GDP_Avg': y_gdp[mask_gdp].mean() if mask_gdp.any() else np.nan,
                'Recent_Land_Avg': y_land[mask_land].mean() if mask_land.any() else np.nan
            })
        
        self.country_trends = pd.DataFrame(trends)
        print(f"✓ Analyzed {len(self.country_trends)} countries")
        return self.country_trends
    
    def _classify_pattern(self, gdp_trend, land_trend):
        """Classify into one of the four transformation patterns"""
        
        patterns = {
            ('↓', '≈'): 'Structural Transformation',
            ('↓', '↓'): 'Urbanization / Land Conversion',
            ('↑', '↑'): 'Agrarian Expansion',
            ('↑', '≈'): 'Productivity Growth',
            ('≈', '↓'): 'Land Optimization',
            ('≈', '≈'): 'Stagnant Structure',
            ('≈', '↑'): 'Land Expansion without Growth',
            ('↓', '↑'): 'Inefficient Expansion',
            ('↑', '↓'): 'Sustainable Intensification'
        }
        
        return patterns.get((gdp_trend, land_trend), 'Unclassified')
    
    def calculate_sti_series(self):
        """
        Calculate Structural Transformation Index (STI) over time
        STI = (Agricultural GDP %) / (Agricultural Land %)
        """
        print("\nCalculating Structural Transformation Index (STI)...")
        
        # Create copy to avoid modifying original
        df_sti = self.df.copy()
        
        # Calculate STI
        df_sti['STI'] = df_sti['Agr Gdp Percent'] / df_sti['Land Percent']
        
        # Handle infinities and NaN
        df_sti['STI'] = df_sti['STI'].replace([np.inf, -np.inf], np.nan)
        
        # Calculate STI trend for each country
        sti_trends = []
        
        for country in df_sti['Country Name'].unique():
            country_data = df_sti[df_sti['Country Name'] == country].copy()
            
            # Sort by year and drop NaN
            country_data = country_data.sort_values('Year')
            country_data = country_data.dropna(subset=['STI'])
            
            if len(country_data) >= 10:
                # Calculate STI trend
                X = country_data['Year'].values
                y = country_data['STI'].values
                
                slope, intercept, r_value, p_value, std_err = stats.linregress(X, y)
                
                sti_trends.append({
                    'Country Name': country,
                    'STI_Slope': slope,
                    'STI_Intercept': intercept,
                    'STI_R2': r_value**2,
                    'STI_pval': p_value,
                    'STI_Trend': 'Rising' if slope > 0.001 else ('Falling' if slope < -0.001 else 'Stable'),
                    'Initial_STI': y[0] if len(y) > 0 else np.nan,
                    'Final_STI': y[-1] if len(y) > 0 else np.nan,
                    'STI_Change_Pct': ((y[-1] - y[0]) / y[0] * 100) if len(y) > 0 and y[0] != 0 else np.nan
                })
        
        self.sti_series = df_sti
        self.sti_trends = pd.DataFrame(sti_trends)
        
        print(f"✓ Calculated STI for {len(df_sti['Country Name'].unique())} countries")
        return df_sti, pd.DataFrame(sti_trends)
    
    def identify_transformation_stages(self):
        """
        Identify which stage of transformation each country is in
        Based on both GDP share and STI trend
        """
        if self.country_trends is None:
            self.calculate_trends()
        
        if self.sti_trends is None:
            self.calculate_sti_series()
        
        # Merge trends
        merged = pd.merge(
            self.country_trends,
            self.sti_trends[['Country Name', 'STI_Trend', 'STI_Change_Pct']],
            on='Country Name',
            how='left'
        )
        
        # Classify stage
        conditions = [
            (merged['Recent_GDP_Avg'] < 5) & (merged['STI_Trend'] == 'Falling'),
            (merged['Recent_GDP_Avg'] < 10) & (merged['STI_Trend'] == 'Falling'),
            (merged['Recent_GDP_Avg'] < 20) & (merged['STI_Trend'] == 'Stable'),
            (merged['Recent_GDP_Avg'] >= 20) & (merged['STI_Trend'] == 'Rising'),
            (merged['Recent_GDP_Avg'] < 5) & (merged['STI_Trend'] == 'Rising'),
        ]
        
        choices = [
            'Post-Agricultural Economy',
            'Transforming Economy',
            'Middle-Income Transition',
            'Agriculture-Dependent',
            'Early Development'
        ]
        
        merged['Transformation_Stage'] = np.select(conditions, choices, default='Unclassified')
        
        return merged
    
    def create_transformation_matrix(self):
        """Create 2x2 matrix of GDP vs Land trends"""
        
        if self.country_trends is None:
            self.calculate_trends()
        
        # Count countries in each pattern
        pattern_counts = self.country_trends['Transformation_Pattern'].value_counts()
        
        # Create matrix visualization
        patterns = self.country_trends.groupby(['GDP_Trend_Direction', 'Land_Trend_Direction']).size().unstack(fill_value=0)
        
        print("\n📊 TRANSFORMATION MATRIX (GDP Trend × Land Trend)")
        print("=" * 50)
        print(patterns)
        
        print("\n🔍 INTERPRETATION:")
        print("-" * 30)
        for pattern, count in pattern_counts.items():
            print(f"{pattern}: {count} countries")
        
        return patterns
    
    def get_country_case_study(self, country_name):
        """Generate detailed case study for a specific country"""
        
        country_data = self.df[self.df['Country Name'] == country_name].copy()
        country_data = country_data.sort_values('Year')
        
        if len(country_data) == 0:
            print(f"No data for {country_name}")
            return None
        
        # Calculate metrics
        country_data['STI'] = country_data['Agr Gdp Percent'] / country_data['Land Percent']
        
        # Get trends
        from scipy.stats import linregress
        
        # GDP trend
        gdp_data = country_data.dropna(subset=['Agr Gdp Percent'])
        if len(gdp_data) >= 5:
            gdp_slope, _, _, gdp_pval, _ = linregress(
                gdp_data['Year'], gdp_data['Agr Gdp Percent']
            )
        else:
            gdp_slope, gdp_pval = np.nan, np.nan
        
        # Land trend
        land_data = country_data.dropna(subset=['Land Percent'])
        if len(land_data) >= 5:
            land_slope, _, _, land_pval, _ = linregress(
                land_data['Year'], land_data['Land Percent']
            )
        else:
            land_slope, land_pval = np.nan, np.nan
        
        # STI trend
        sti_data = country_data.dropna(subset=['STI'])
        if len(sti_data) >= 5:
            sti_slope, sti_intercept, sti_r, sti_pval, _ = linregress(
                sti_data['Year'], sti_data['STI']
            )
        else:
            sti_slope, sti_pval = np.nan, np.nan
        
        # Compile report
        report = {
            'Country': country_name,
            'Years_Available': f"{country_data['Year'].min()} - {country_data['Year'].max()}",
            'GDP_Trend': f"{'↓' if gdp_slope < -0.1 else ('↑' if gdp_slope > 0.1 else '≈')} (slope: {gdp_slope:.3f}, p={gdp_pval:.3f})",
            'Land_Trend': f"{'↓' if land_slope < -0.05 else ('↑' if land_slope > 0.05 else '≈')} (slope: {land_slope:.3f}, p={land_pval:.3f})",
            'STI_Trend': f"{'↑' if sti_slope > 0.001 else ('↓' if sti_slope < -0.001 else '≈')} (slope: {sti_slope:.4f}, p={sti_pval:.3f})",
            'Initial_State': f"GDP: {country_data['Agr Gdp Percent'].iloc[0]:.1f}%, Land: {country_data['Land Percent'].iloc[0]:.1f}%",
            'Final_State': f"GDP: {country_data['Agr Gdp Percent'].iloc[-1]:.1f}%, Land: {country_data['Land Percent'].iloc[-1]:.1f}%",
            'STI_Change': f"{(country_data['STI'].iloc[-1] - country_data['STI'].iloc[0]) / country_data['STI'].iloc[0] * 100:.1f}%",
            'Interpretation': self._classify_pattern(
                '↓' if gdp_slope < -0.1 else ('↑' if gdp_slope > 0.1 else '≈'),
                '↓' if land_slope < -0.05 else ('↑' if land_slope > 0.05 else '≈')
            )
        }
        
        return report
    
    def save_results(self):
        """Save all analysis results"""
        import os
        
        os.makedirs('outputs', exist_ok=True)
        
        if self.country_trends is not None:
            self.country_trends.to_csv('outputs/transformation_patterns.csv', index=False)
            print("✓ Saved: outputs/transformation_patterns.csv")
        
        if hasattr(self, 'sti_series') and self.sti_series is not None:
            self.sti_series.to_csv('outputs/sti_time_series.csv', index=False)
            print("✓ Saved: outputs/sti_time_series.csv")
        
        if hasattr(self, 'sti_trends') and self.sti_trends is not None:
            self.sti_trends.to_csv('outputs/sti_trends.csv', index=False)
            print("✓ Saved: outputs/sti_trends.csv")


# Visualization Module
class TransformationVisualizer:
    """Create visualizations for structural transformation analysis"""
    
    def __init__(self, analyzer):
        self.analyzer = analyzer
        
    def plot_transformation_matrix(self):
        """Visualize the 2x2 transformation matrix"""
        
        if self.analyzer.country_trends is None:
            self.analyzer.calculate_trends()
        
        df = self.analyzer.country_trends.copy()
        
        # Create pivot table for heatmap
        pivot = df.pivot_table(
            index='GDP_Trend_Direction',
            columns='Land_Trend_Direction',
            values='Country Name',
            aggfunc='count',
            fill_value=0
        )
        
        # Order the index and columns
        order = ['↑', '≈', '↓']
        pivot = pivot.reindex(index=order, columns=order, fill_value=0)
        
        # Plot
        plt.figure(figsize=(10, 8))
        sns.heatmap(pivot, annot=True, fmt='d', cmap='YlOrRd', 
                   cbar_kws={'label': 'Number of Countries'})
        
        plt.title('Structural Transformation Matrix\n(GDP Trend vs Land Trend)', fontsize=16)
        plt.xlabel('Agricultural Land Trend', fontsize=12)
        plt.ylabel('Agricultural GDP Trend', fontsize=12)
        plt.tight_layout()
        plt.savefig('outputs/transformation_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✓ Saved: outputs/transformation_matrix.png")
    
    def plot_sti_trends_by_region(self):
        """Plot STI trends for selected countries"""
        
        if self.analyzer.sti_series is None:
            self.analyzer.calculate_sti_series()
        
        df_sti = self.analyzer.sti_series
        
        # Select diverse countries for visualization
        showcase_countries = [
            'United States', 'China', 'India', 'Brazil', 'Germany',
            'Pakistan', 'Nigeria', 'Netherlands', 'Bangladesh', 'Australia'
        ]
        
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # Plot 1: STI over time
        for country in showcase_countries:
            country_data = df_sti[df_sti['Country Name'] == country].copy()
            if len(country_data) > 0:
                axes[0].plot(country_data['Year'], country_data['STI'], 
                           label=country, linewidth=2)
        
        axes[0].set_xlabel('Year')
        axes[0].set_ylabel('Structural Transformation Index (STI)')
        axes[0].set_title('STI Evolution: GDP % / Land %', fontsize=14)
        axes[0].legend(bbox_to_anchor=(1.05, 1), loc='upper left')
        axes[0].grid(True, alpha=0.3)
        
        # Plot 2: GDP vs Land scatter (most recent year)
        latest_year = df_sti['Year'].max()
        latest = df_sti[df_sti['Year'] == latest_year].copy()
        latest = latest.dropna(subset=['Agr Gdp Percent', 'Land Percent', 'STI'])
        
        scatter = axes[1].scatter(latest['Land Percent'], latest['Agr Gdp Percent'],
                                 c=latest['STI'], cmap='RdYlGn', s=50, alpha=0.7)
        
        # Add reference line (STI = 1)
        max_val = max(latest['Land Percent'].max(), latest['Agr Gdp Percent'].max())
        axes[1].plot([0, max_val], [0, max_val], 'k--', alpha=0.5, label='STI = 1')
        
        axes[1].set_xlabel('Agricultural Land (% of total)')
        axes[1].set_ylabel('Agricultural GDP (% of total)')
        axes[1].set_title(f'Agricultural Structure ({latest_year})', fontsize=14)
        plt.colorbar(scatter, ax=axes[1], label='STI')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('outputs/sti_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        print("✓ Saved: outputs/sti_analysis.png")
    
    def plot_country_case_study(self, country_name):
        """Create detailed visualization for a specific country"""
        
        country_data = self.analyzer.df[self.analyzer.df['Country Name'] == country_name].copy()
        country_data = country_data.sort_values('Year')
        
        if len(country_data) == 0:
            print(f"No data for {country_name}")
            return
        
        # Calculate STI
        country_data['STI'] = country_data['Agr Gdp Percent'] / country_data['Land Percent']
        
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # Plot 1: GDP and Land trends
        axes[0, 0].plot(country_data['Year'], country_data['Agr Gdp Percent'], 
                       'b-', linewidth=2, label='GDP %')
        axes[0, 0].plot(country_data['Year'], country_data['Land Percent'], 
                       'g-', linewidth=2, label='Land %')
        axes[0, 0].set_xlabel('Year')
        axes[0, 0].set_ylabel('Percentage')
        axes[0, 0].set_title(f'{country_name}: Agricultural Trends')
        axes[0, 0].legend()
        axes[0, 0].grid(True, alpha=0.3)
        
        # Plot 2: STI over time
        axes[0, 1].plot(country_data['Year'], country_data['STI'], 
                       'r-', linewidth=2)
        axes[0, 1].set_xlabel('Year')
        axes[0, 1].set_ylabel('STI (GDP%/Land%)')
        axes[0, 1].set_title(f'{country_name}: Structural Transformation Index')
        axes[0, 1].grid(True, alpha=0.3)
        
        # Plot 3: GDP vs Land scatter with years color-coded
        scatter = axes[1, 0].scatter(country_data['Land Percent'], 
                                    country_data['Agr Gdp Percent'],
                                    c=country_data['Year'], cmap='viridis', s=50)
        axes[1, 0].plot([0, 100], [0, 100], 'k--', alpha=0.5, label='STI = 1')
        axes[1, 0].set_xlabel('Land %')
        axes[1, 0].set_ylabel('GDP %')
        axes[1, 0].set_title('Transformation Path')
        plt.colorbar(scatter, ax=axes[1, 0], label='Year')
        axes[1, 0].legend()
        axes[1, 0].grid(True, alpha=0.3)
        
        # Plot 4: Recent trends (last 20 years)
        recent = country_data[country_data['Year'] >= country_data['Year'].max() - 20]
        if len(recent) > 0:
            axes[1, 1].bar(recent['Year'] - 0.2, recent['Agr Gdp Percent'], 
                          width=0.4, label='GDP %', alpha=0.7)
            axes[1, 1].bar(recent['Year'] + 0.2, recent['Land Percent'], 
                          width=0.4, label='Land %', alpha=0.7)
            axes[1, 1].set_xlabel('Year')
            axes[1, 1].set_ylabel('Percentage')
            axes[1, 1].set_title('Recent Trends (20 years)')
            axes[1, 1].legend()
            axes[1, 1].grid(True, alpha=0.3)
        
        plt.suptitle(f'{country_name}: Agricultural Structural Transformation Analysis', 
                    fontsize=16, y=1.02)
        plt.tight_layout()
        plt.savefig(f'outputs/{country_name.replace(" ", "_")}_analysis.png', 
                   dpi=300, bbox_inches='tight')
        plt.show()
        
        print(f"✓ Saved: outputs/{country_name.replace(' ', '_')}_analysis.png")


# Main execution
def main():
    """Run the complete structural transformation analysis"""
    
    print("=" * 70)
    print("STRUCTURAL TRANSFORMATION ANALYSIS")
    print("Development Economics Framework")
    print("=" * 70)
    
    # Initialize analyzer
    analyzer = StructuralTransformationAnalyzer()
    
    # 1. Calculate trends
    trends = analyzer.calculate_trends(window_years=15)
    
    # 2. Calculate STI
    sti_series, sti_trends = analyzer.calculate_sti_series()
    
    # 3. Create transformation matrix
    matrix = analyzer.create_transformation_matrix()
    
    # 4. Identify stages
    stages = analyzer.identify_transformation_stages()
    
    # 5. Save results
    analyzer.save_results()
    
    # 6. Generate visualizations
    visualizer = TransformationVisualizer(analyzer)
    visualizer.plot_transformation_matrix()
    visualizer.plot_sti_trends_by_region()
    
    # 7. Case studies
    print("\n" + "=" * 70)
    print("CASE STUDY ANALYSIS")
    print("=" * 70)
    
    for country in ['Pakistan', 'India', 'China', 'United States', 'Netherlands']:
        report = analyzer.get_country_case_study(country)
        if report:
            print(f"\n📌 {country}:")
            print(f"   Pattern: {report['Interpretation']}")
            print(f"   GDP Trend: {report['GDP_Trend']}")
            print(f"   Land Trend: {report['Land_Trend']}")
            print(f"   STI Trend: {report['STI_Trend']}")
            print(f"   STI Change: {report['STI_Change']}")
    
    # 8. Create detailed case study for Pakistan
    visualizer.plot_country_case_study('Pakistan')
    
    print("\n" + "=" * 70)
    print("✅ ANALYSIS COMPLETE!")
    print("Outputs saved to 'outputs/' folder")
    print("\n📊 Key files generated:")
    print("   - transformation_patterns.csv")
    print("   - sti_time_series.csv") 
    print("   - sti_trends.csv")
    print("   - transformation_matrix.png")
    print("   - sti_analysis.png")
    print("   - Pakistan_analysis.png")
    print("=" * 70)
    
    return analyzer


if __name__ == "__main__":
    analyzer = main()
    