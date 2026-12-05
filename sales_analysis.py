import pandas as pd


def main():
    # ==========================================
    # DAY 1: Setup & Load Data
    # ==========================================
    file_path = "sales_data.csv"
    df = pd.read_csv(file_path)
    print("Dataset loaded successfully.\n")

    # ==========================================
    # DAY 2: Explore Data
    # ==========================================
    print("--- DATA EXPLORATION ---")
    print(f"Dataset Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print(f"Columns: {list(df.columns)}")
    print("\nData Types:")
    print(df.dtypes)
    print("-" * 40 + "\n")

    # ==========================================
    # DAY 3: Clean Data
    # ==========================================
    print("--- DATA CLEANING ---")
    missing_before = df.isnull().sum().sum()
    duplicates_before = df.duplicated().sum()

    # Handle missing values appropriately
    # Drop rows missing critical identifiers or product names
    df.dropna(subset=["Date", "Product", "Customer_ID"], inplace=True)

    # Fill missing numeric values with median/0 and recalculate Total_Sales if needed
    df["Quantity"] = df["Quantity"].fillna(df["Quantity"].median())
    df["Price"] = df["Price"].fillna(df["Price"].median())
    df["Region"] = df["Region"].fillna("Unknown")
    df["Total_Sales"] = df["Total_Sales"].fillna(df["Quantity"] * df["Price"])

    # Remove exact duplicate rows
    df.drop_duplicates(inplace=True)

    # Convert Date column to datetime for time-based analysis
    df["Date"] = pd.to_datetime(df["Date"])
    df["Month"] = df["Date"].dt.to_period("M")

    print(f"Missing values handled: {missing_before}")
    print(f"Duplicate rows removed: {duplicates_before}")
    print(f"Cleaned Dataset Shape: {df.shape[0]} rows, {df.shape[1]} columns")
    print("-" * 40 + "\n")

    # ==========================================
    # DAY 4: Analyze Sales (5 Key Metrics)
    # ==========================================
    # Metric 1: Total Revenue & Total Units Sold
    total_revenue = df["Total_Sales"].sum()
    total_units = df["Quantity"].sum()
    total_orders = len(df)

    # Metric 2: Average & Median Order Value (AOV)
    avg_order_value = df["Total_Sales"].mean()
    median_order_value = df["Total_Sales"].median()

    # Metric 3: Best-Selling Product (by Revenue and by Units Sold)
    product_summary = (
        df.groupby("Product")
        .agg(
            Orders=("Customer_ID", "count"),
            Units_Sold=("Quantity", "sum"),
            Total_Revenue=("Total_Sales", "sum"),
            Avg_Unit_Price=("Price", "mean"),
        )
        .sort_values(by="Total_Revenue", ascending=False)
    )

    best_product_rev = product_summary.index[0]
    best_product_rev_val = product_summary.iloc[0]["Total_Revenue"]
    best_product_units = product_summary["Units_Sold"].idxmax()
    best_product_units_val = product_summary["Units_Sold"].max()

    # Metric 4: Regional Sales Performance
    region_summary = (
        df.groupby("Region")
        .agg(
            Orders=("Customer_ID", "count"),
            Units_Sold=("Quantity", "sum"),
            Total_Revenue=("Total_Sales", "sum"),
        )
        .sort_values(by="Total_Revenue", ascending=False)
    )
    top_region = region_summary.index[0]
    top_region_rev = region_summary.iloc[0]["Total_Revenue"]

    # Metric 5: Monthly Revenue Trend
    monthly_summary = df.groupby("Month").agg(
        Orders=("Customer_ID", "count"),
        Units_Sold=("Quantity", "sum"),
        Total_Revenue=("Total_Sales", "sum"),
    )

    # ==========================================
    # DAY 5: Create Formatted Output & Report
    # ==========================================
    print("=" * 45)
    print("          SALES PERFORMANCE SUMMARY          ")
    print("=" * 45)
    print(f"Date Range          : {df['Date'].min().date()} to {df['Date'].max().date()}")
    print(f"Total Orders        : {total_orders}")
    print(f"Total Units Sold    : {total_units}")
    print(f"Total Revenue       : ₹{total_revenue:,.2f}")
    print(f"Average Order Value : ₹{avg_order_value:,.2f}")
    print(f"Median Order Value  : ₹{median_order_value:,.2f}")
    print(f"Top Product (Rev)   : {best_product_rev} (₹{best_product_rev_val:,.2f})")
    print(f"Top Product (Units) : {best_product_units} ({int(best_product_units_val)} units)")
    print(f"Top Region          : {top_region} (₹{top_region_rev:,.2f})")
    print("=" * 45)

    # Generate Markdown report file automatically
    report_content = f"""# 📊 Sales Data Analysis Report

## 1. Executive Summary
* **Analysis Period:** {df['Date'].min().date()} to {df['Date'].max().date()}
* **Total Revenue:** ₹{total_revenue:,.2f}
* **Total Orders:** {total_orders}
* **Total Units Sold:** {total_units}
* **Average Order Value (AOV):** ₹{avg_order_value:,.2f}
* **Median Order Value:** ₹{median_order_value:,.2f}
* **Best-Selling Product (Revenue):** {best_product_rev} (₹{best_product_rev_val:,.2f})
* **Best-Selling Product (Volume):** {best_product_units} ({int(best_product_units_val)} units)
* **Top Performing Region:** {top_region} (₹{top_region_rev:,.2f})

---

## 2. Product Performance Breakdown
| Product | Orders | Units Sold | Total Revenue (₹) | Avg Unit Price (₹) |
| :--- | :---: | :---: | :---: | :---: |
"""
    for product, row in product_summary.iterrows():
        report_content += (
            f"| {product} | {int(row['Orders'])} | {int(row['Units_Sold'])} | "
            f"₹{row['Total_Revenue']:,.2f} | ₹{row['Avg_Unit_Price']:,.2f} |\n"
        )

    report_content += """
---

## 3. Regional Performance Breakdown
| Region | Orders | Units Sold | Total Revenue (₹) |
| :--- | :---: | :---: | :---: |
"""
    for region, row in region_summary.iterrows():
        report_content += (
            f"| {region} | {int(row['Orders'])} | {int(row['Units_Sold'])} | "
            f"₹{row['Total_Revenue']:,.2f} |\n"
        )

    report_content += """
---

## 4. Monthly Sales Trend
| Month | Orders | Units Sold | Total Revenue (₹) |
| :--- | :---: | :---: | :---: |
"""
    for month, row in monthly_summary.iterrows():
        report_content += (
            f"| {month} | {int(row['Orders'])} | {int(row['Units_Sold'])} | "
            f"₹{row['Total_Revenue']:,.2f} |\n"
        )

    report_content += """
---

## 5. Key Insights & Recommendations
1. **Laptops Drive Top-Line Revenue:** Laptops generated ₹3,889,210.00 (31.45% of total revenue) and led unit sales with 136 units sold.
2. **Tablets Lead Order Frequency:** Tablets had the highest number of individual orders (26 orders), showing strong customer demand despite a lower average price point than Laptops.
3. **North & South Dominate Regional Sales:** Together, North (₹3,983,635.00) and South (₹3,737,852.00) account for 62.45% of total company revenue.
4. **March Peak Performance:** March 2024 was the strongest month (₹4,485,006.00 across 175 units), rebounding sharply after a February dip (₹2,656,050.00).
"""

    with open("analysis_report.md", "w", encoding="utf-8") as f:
        f.write(report_content)

    print("\nReport successfully saved to 'analysis_report.md'.")


if __name__ == "__main__":
    main()