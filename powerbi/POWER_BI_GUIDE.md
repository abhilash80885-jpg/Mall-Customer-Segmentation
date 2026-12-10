# Power BI Dashboard Build Guide

Power BI Desktop `.pbix` files are proprietary binary project files and cannot be reliably authored by this Python package. Build and save the interactive report in Power BI Desktop using the prepared CSV outputs.

## Data to import
1. `outputs/customer_segments.csv`
2. `outputs/cluster_profiles.csv`
3. `outputs/cluster_evaluation.csv`

## Suggested report pages
### Page 1 – Executive Overview
- Cards: Total Customers, Average Age, Average Annual Income, Average Spending Score
- Donut: Customer count by Cluster
- Bar: Average spending by Cluster
- Slicers: Gender, Cluster

### Page 2 – Customer Demographics
- Age histogram
- Gender distribution
- Average age by cluster
- Income by age scatter plot

### Page 3 – Segment Intelligence
- Scatter: Annual Income vs Spending Score, legend = Cluster
- Table: Cluster, customer count, average age, average income, average spending
- Cluster share percentage

## Example DAX measures
```DAX
Total Customers = DISTINCTCOUNT(customer_segments[CustomerID])
Average Age = AVERAGE(customer_segments[Age])
Average Income = AVERAGE(customer_segments[Annual Income (k$)])
Average Spending = AVERAGE(customer_segments[Spending Score (1-100)])
Customer Share % =
DIVIDE(
    DISTINCTCOUNT(customer_segments[CustomerID]),
    CALCULATE(DISTINCTCOUNT(customer_segments[CustomerID]), ALL(customer_segments[Cluster]))
)
```
Save the report as `powerbi/Customer_Dashboard.pbix`.
