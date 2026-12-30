# Databricks — From Raw Data to Intelligent Decisions

Academic demonstration by Ghailan Al-Hamzi | ENG AI TECH.

This self-contained SQL example illustrates the Medallion Architecture on nine synthetic e-commerce order events.

1. Bronze: raw events with duplicates, mixed date formats and invalid amounts.
2. Silver: normalize dates, classify data quality and remove duplicate or invalid rows.
3. Gold: aggregate completed-order revenue and calculate dashboard KPIs.

Run `demo.sql` in a new Databricks SQL session supporting the functions used in the script; execute statements in order. All views are temporary and the data is synthetic. This illustrates logical Bronze/Silver/Gold layers, not persistent Delta Lake tables or time travel.

Expected sample results based on the statements and the nine input events (not a measured runtime benchmark): daily revenue USD 200, 150 and 300; total USD 650; 5 completed orders; average USD 130.

**Status:** synthetic fixture totals verified through an independent Python reference calculation. No live Databricks execution was performed. See the [validation report](../VALIDATION.md).

Presentation: [ENG AI TECH portfolio](https://eng-ai-tech-portfolio.coatedplover513.chatgpt.site/#work).
