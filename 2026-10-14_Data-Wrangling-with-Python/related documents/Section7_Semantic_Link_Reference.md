# Section 7: Semantic Link Quick Reference

## What is Semantic Link?

**sempy** bridges the gap between Lakehouse (Spark/Delta) and Semantic Models (Power BI):

```
┌─────────────────┐         ┌─────────────────┐
│   Lakehouse     │◄──────►│  Semantic Model │
│   (Delta/Spark) │  sempy │  (Power BI)     │
└─────────────────┘         └─────────────────┘
```

## Import

```python
import sempy.fabric as fabric
```

---

## Core Functions

### Discovery

```python
# List semantic models in workspace
datasets = fabric.list_datasets()

# List workspaces
workspaces = fabric.list_workspaces()
```

### Explore Model Structure

```python
# Tables in model
tables = fabric.list_tables(dataset="MyModel")

# Columns
columns = fabric.list_columns(dataset="MyModel")

# Measures (DAX!)
measures = fabric.list_measures(dataset="MyModel")

# Relationships
relationships = fabric.list_relationships(dataset="MyModel")
```

### Read Data

```python
# Read entire table (returns pandas DataFrame)
df = fabric.read_table(dataset="MyModel", table="Sales")

# ⚠️ Warning: Don't use for large tables!
# Use evaluate_dax() with aggregations instead
```

### Execute DAX 🔥

```python
# Simple query
result = fabric.evaluate_dax(
    dataset="MyModel",
    dax_string="""
    EVALUATE
    SUMMARIZECOLUMNS(
        'Date'[Year],
        "Total Sales", [Total Sales]
    )
    """
)

# Use existing measures!
result = fabric.evaluate_dax(
    dataset="MyModel",
    dax_string="""
    EVALUATE
    SUMMARIZECOLUMNS(
        dim_set[theme_root],
        "Parts", [Total Parts],
        "Spare %", [Spare Parts %]
    )
    """
)
```

### Dynamic Measures (DEFINE)

```python
# Create measures inline without modifying the model
result = fabric.evaluate_dax(
    dataset="MyModel",
    dax_string="""
    DEFINE
        MEASURE fact_set_parts[YoY Growth] = 
            DIVIDE(
                [Total Parts] - CALCULATE([Total Parts], DATEADD('Date'[Date], -1, YEAR)),
                CALCULATE([Total Parts], DATEADD('Date'[Date], -1, YEAR))
            )
    EVALUATE
    SUMMARIZECOLUMNS(
        'Date'[Year],
        "Total Parts", [Total Parts],
        "YoY Growth", [YoY Growth]
    )
    """
)
```

### Refresh Model

```python
# Trigger refresh
fabric.refresh_dataset(dataset="MyModel")

# Refresh specific tables
fabric.refresh_dataset(dataset="MyModel", tables=["Sales", "Products"])
```

---

## The Hybrid Approach (Recommended)

| Step | Method | Why |
|------|--------|-----|
| Create model + select tables | **Power BI UI** | Schema-enabled lakehouses not yet supported in sempy_labs |
| Add relationships | **Python (TOM)** | Scriptable, repeatable, version-controllable |
| Add measures | **Python (TOM)** | Scriptable, repeatable, version-controllable |
| Query with DAX | **Python (sempy)** | Data validation, analytics in notebooks |

### Workflow
1. **Create model via UI** (select tables from lakehouse)
2. **Refresh the model** ← Essential for relationships!
3. **Add relationships via Python** (`tom.add_relationship()`)
4. **Add measures via Python** (`tom.add_measure()`)
5. **Query with DAX** (`fabric.evaluate_dax()`)
6. **Validate** (compare Spark vs DAX results)

---

## Validation Pattern

```python
def validate_metric(metric_name, spark_value, dax_value, tolerance=0.01):
    """Compare Spark vs DAX results"""
    diff = abs(spark_value - dax_value)
    pct_diff = diff / dax_value if dax_value != 0 else 0
    
    status = "✓ PASS" if pct_diff <= tolerance else "✗ FAIL"
    print(f"{metric_name}: {status}")
    print(f"  Spark: {spark_value:,.0f}")
    print(f"  DAX:   {dax_value:,.0f}")
    print(f"  Diff:  {pct_diff:.2%}")
    
    return pct_diff <= tolerance
```

---

## Common DAX Patterns for sempy

### TOPN
```python
"""
EVALUATE
TOPN(10, SUMMARIZECOLUMNS(dim_color[color_name], "Total", [Total Parts]), [Total], DESC)
"""
```

### With Filters
```python
"""
EVALUATE
CALCULATETABLE(
    SUMMARIZECOLUMNS(dim_set[theme_root], "Parts", [Total Parts]),
    dim_date[year] >= 2020
)
"""
```

### Measure Reuse
```python
"""
EVALUATE
SUMMARIZECOLUMNS(
    dim_date[decade_name],
    "Parts", [Total Parts],
    "Spare", [Spare Parts],
    "Spare %", [Spare Parts %],
    "Avg Parts", [Avg Parts per Set]
)
"""
```

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `Dataset not found` | Wrong name or no access | Check `list_datasets()` |
| `Timeout` | Large query | Use aggregations, add filters |
| `Memory error` | `read_table()` on big table | Use Spark instead |
| `DAX syntax error` | Invalid DAX | Test in Power BI first |
| Numbers don't match | Model not refreshed | Call `refresh_dataset()` |

---

## Best Practices

1. **Use `evaluate_dax()` for aggregations** - Don't pull raw data then aggregate in Python
2. **Leverage existing measures** - Don't rewrite business logic
3. **Validate after ETL** - Compare lakehouse totals with semantic model
4. **Small tables only for `read_table()`** - Dimensions yes, facts no
5. **Test DAX in Power BI first** - Easier to debug there

---

## Links

- [Semantic Link Documentation](https://learn.microsoft.com/en-us/fabric/data-science/semantic-link-overview)
- [sempy API Reference](https://learn.microsoft.com/en-us/python/api/semantic-link/overview-semantic-link)
- [DAX Reference](https://learn.microsoft.com/en-us/dax/)
