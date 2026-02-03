# 🌾 Agricultural Structural Transformation Analysis

*A data-driven investigation into how countries transition from agricultural to industrial and service-based economies.*

---

## 📌 Project Overview

This project analyzes **agricultural structural transformation** using long-run World Bank data (1961–2023). It focuses on how the **economic importance of agriculture** changes relative to **land use**, helping us understand development trajectories across countries.

The analysis is especially relevant for **development economics, agricultural economics, and policy analysis**, with a strong use case for countries like **Pakistan**.

---

## 🎯 Core Research Questions

* How is agriculture’s role in GDP changing over time across countries?
* Is agricultural land use shrinking, expanding, or remaining stable?
* Where does Pakistan stand in this transformation compared to peers?

---

## 📊 Key Indicators Used

1. **Agricultural GDP (% of total GDP)**
   → Measures the economic importance of agriculture.

2. **Agricultural Land (% of total land area)**
   → Measures the physical land commitment to agriculture.

3. **Structural Transformation Index (STI)**

   ```text
   STI = Agricultural GDP (%) / Agricultural Land (%)
   ```

   **Interpretation:**

   * STI ↑ → Higher economic value per unit of land
   * STI ↓ → Economy diversifying away from agriculture

---

## 🔬 Methodology

### 1️⃣ Trend Estimation

For each country, linear regression is applied to the **last 15 years** of data (configurable):

* GDP trend slope
* Land-use trend slope
* Statistical significance (p-values)

Trends are classified as:

* **Increasing (↑)**
* **Decreasing (↓)**
* **Stable (≈)**

---

### 2️⃣ Structural Pattern Classification

Countries are grouped based on combined GDP and land trends:

| GDP Trend | Land Trend | Pattern                        |
| --------- | ---------- | ------------------------------ |
| ↓         | ≈          | Structural Transformation      |
| ↓         | ↓          | Urbanization / Land Conversion |
| ↑         | ↑          | Agrarian Expansion             |
| ↑         | ≈          | Productivity Growth            |
| ≈         | ≈          | Stagnant Structure             |

This provides an intuitive **development-stage lens**.

---

### 3️⃣ Structural Transformation Index (STI) Trends

We analyze STI over time to identify whether:

* Agriculture is becoming **more productive**
* The economy is **diversifying**
* The structure is **stagnant**

---

## 🚀 How to Run the Project

### Prerequisites

* Python 3.8+
* Basic familiarity with Python and data analysis

### Installation

```bash
pip install -r requirements.txt
```

### Data Requirement

The processed dataset must exist at:

```text
data/processed/processed_agricultural_data.csv
```

> ℹ️ Raw data is excluded from the repository. The processed file is included because it is small and sufficient to reproduce results.

### Run Analysis

```bash
python analyze_structural_transformation.py
```

---

## 📁 Project Structure

```text
agricultural-structural-transformation/
├── src/
│ └── analyze_structural_transformation.py # Main analysis script
├── data/
│ └── processed/
│ └── processed_agricultural_data.csv
├── outputs/
│ ├── models/
│ │ ├── transformation_patterns.csv
│ │ ├── sti_time_series.csv
│ │ └── sti_trends.csv
│ └── figures/
│ ├── Pakistan_analysis.png
│ ├── sti_analysis.png
│ └── transformation_matrix.png
├── requirements.txt
├── .gitignore
├── README.md
```

---

## 📈 Outputs Generated

* **Country-level transformation patterns**
* **STI time series and trend estimates**
* **Heatmaps and country case-study plots**
* **CSV outputs for further econometric work**

---

## 🇵🇰 Example Insight: Pakistan

Typical findings for Pakistan show:

* Agricultural GDP share → **Declining**
* Agricultural land share → **Largely stable**
* STI → **Falling gradually**

📌 Interpretation: Pakistan is undergoing **structural transformation**, but at a **slow pace**, highlighting the need for productivity-enhancing policies.

---

## ⚠️ Limitations

* STI is a simplified indicator (does not capture labor shifts)
* Linear trends may miss structural breaks
* Missing data for some countries
* Correlation ≠ causation


---

## 📄 License

MIT License — free to use, modify, and build upon.

---

## 🙏 Acknowledgments

* World Bank Open Data
* Development economics research community
* Python open-source ecosystem
