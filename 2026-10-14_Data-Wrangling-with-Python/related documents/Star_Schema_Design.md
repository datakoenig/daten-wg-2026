# Rebrickable Star Schema Design

## Entity Relationship Diagram

```mermaid
erDiagram
    fact_set_parts ||--o{ dim_set : set_key
    fact_set_parts ||--o{ dim_part : part_key
    fact_set_parts ||--o{ dim_color : color_key
    fact_set_parts ||--o{ dim_date : date_key

    dim_set {
        int set_key PK
        string set_num
        string set_name
        int release_year
        int num_parts
        string img_url
        string theme_name
        string theme_parent
        string theme_root
    }

    dim_part {
        int part_key PK
        string part_num
        string part_name
        string category_name
        string part_material
    }

    dim_color {
        int color_key PK
        int color_id
        string color_name
        string rgb_hex
        boolean is_transparent
    }

    dim_date {
        int date_key PK
        int year
        int decade
        string decade_name
        string era
    }

    fact_set_parts {
        int set_key FK
        int part_key FK
        int color_key FK
        int date_key FK
        int quantity
        boolean is_spare
    }
```

## Grain

**One row per part-color combination per set**

Example: If set 75192-1 (Millennium Falcon) contains 15 white 2x4 bricks, that's one row with quantity=15.

## Source to Target Mapping

### dim_color
| Target Column | Source | Transformation |
|---------------|--------|----------------|
| color_key | Generated | `monotonically_increasing_id()` |
| color_id | colors.id | Direct |
| color_name | colors.name | Direct |
| rgb_hex | colors.rgb | Direct |
| is_transparent | colors.is_trans | `"t"` → `True`, else `False` |

### dim_part
| Target Column | Source | Transformation |
|---------------|--------|----------------|
| part_key | Generated | `monotonically_increasing_id()` |
| part_num | parts.part_num | Direct |
| part_name | parts.name | Direct |
| category_name | part_categories.name | Joined via part_cat_id |
| part_material | parts.part_material | Direct |

### dim_date
| Target Column | Source | Transformation |
|---------------|--------|----------------|
| date_key | sets.year | Direct (year = surrogate key) |
| year | sets.year | Direct |
| decade | Derived | `floor(year / 10) * 10` |
| decade_name | Derived | `"1990s"`, `"2000s"`, etc. |
| era | Derived | Classification logic |

### dim_set (Flattened Theme Hierarchy)
| Target Column | Source | Transformation |
|---------------|--------|----------------|
| set_key | Generated | `monotonically_increasing_id()` |
| set_num | sets.set_num | Direct (natural key) |
| set_name | sets.name | Direct |
| release_year | sets.year | Direct |
| num_parts | sets.num_parts | Direct |
| img_url | sets.img_url | Direct |
| theme_name | themes.name | Joined via theme_id (leaf) |
| theme_parent | themes.name | Self-join on parent_id |
| theme_root | themes.name | Recursive to root |

### fact_set_parts
| Target Column | Source | Transformation |
|---------------|--------|----------------|
| set_key | dim_set | Lookup via set_num |
| part_key | dim_part | Lookup via part_num |
| color_key | dim_color | Lookup via color_id |
| date_key | dim_set.release_year | Direct |
| quantity | inventory_parts.quantity | Direct |
| is_spare | inventory_parts.is_spare | `"t"` → `True`, else `False` |

## Date Dimension: Era Classification

| Era | Years | Description |
|-----|-------|-------------|
| Early | < 1978 | Pre-minifig era |
| Classic | 1978-1989 | Classic Space, Castle, Town |
| Pre-Licensed | 1990-1998 | Expanded themes, no licenses |
| Licensed Era | 1999-2009 | Star Wars, Harry Potter begin |
| Modern | 2010+ | UCS sets, complex builds |

## Sample Analytical Queries

### Top colors by total parts
```sql
SELECT c.color_name, SUM(f.quantity) as total
FROM fact_set_parts f
JOIN dim_color c ON f.color_key = c.color_key
GROUP BY c.color_name
ORDER BY total DESC
```

### Set complexity by decade
```sql
SELECT d.decade_name, AVG(s.num_parts) as avg_parts
FROM dim_set s
JOIN dim_date d ON s.release_year = d.year
GROUP BY d.decade_name, d.decade
ORDER BY d.decade
```

### Spare parts ratio by theme
```sql
SELECT s.theme_root,
       SUM(CASE WHEN f.is_spare THEN f.quantity ELSE 0 END) * 100.0 / SUM(f.quantity) as spare_pct
FROM fact_set_parts f
JOIN dim_set s ON f.set_key = s.set_key
GROUP BY s.theme_root
```

## DAX Measures (for Semantic Model)

```dax
Total Parts = SUM(fact_set_parts[quantity])

Spare Parts = CALCULATE(SUM(fact_set_parts[quantity]), fact_set_parts[is_spare] = TRUE)

Spare Parts % = DIVIDE([Spare Parts], [Total Parts], 0)

Distinct Colors = DISTINCTCOUNT(fact_set_parts[color_key])

Avg Parts per Set = AVERAGEX(VALUES(dim_set[set_key]), RELATED(dim_set[num_parts]))
```

## Liquid Clustering

Fact table clustered by `(date_key, set_key)` for optimal performance on:
- Time-based filtering (decade, era analysis)
- Set-based analysis (drill into specific sets)
