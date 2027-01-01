"""Sales data cleaning demo. The data is synthetic."""
import random
import pandas as pd

def make_raw(n=500, seed=42):
    random.seed(seed)
    cities = ["Cairo", "cairo ", "CAIRO", "Alexandria", " alexandria", "Giza", "giza", ""]
    prices = {"Keyboard": 350, "Mouse": 200, "Monitor": 4200, "Headset": 650}
    rows = []
    for i in range(1, n + 1):
        product = random.choice(list(prices))
        date = pd.Timestamp("2026-01-01") + pd.Timedelta(days=random.randrange(365))
        rows.append({
            "order_id": i,
            "order_date": date.strftime(random.choice(["%Y-%m-%d", "%d/%m/%Y"])),
            "city": random.choice(cities),
            "product": random.choice([product, product.lower(), f" {product} "]),
            "quantity": random.choice([1, 2, 3, 4, 5, -1, None]),
            "unit_price": prices[product],
        })
    rows += random.sample(rows, 25)  # duplicates
    return pd.DataFrame(rows)

def parse_date(value):
    fmt = "%d/%m/%Y" if "/" in value else "%Y-%m-%d"
    return pd.to_datetime(value, format=fmt)

def clean(raw):
    df = raw.drop_duplicates().copy()
    df["order_date"] = df["order_date"].apply(parse_date)
    df["city"] = df["city"].str.strip().str.title().replace("", "Unknown")
    df["product"] = df["product"].str.strip().str.title()
    bad = df["quantity"].isna() | (df["quantity"] <= 0)
    rejected = df[bad]
    good = df[~bad].copy()
    good["quantity"] = good["quantity"].astype(int)
    good["total"] = good["quantity"] * good["unit_price"]
    return good, rejected

if __name__ == "__main__":
    raw = make_raw()
    good, rejected = clean(raw)
    assert good["order_id"].is_unique
    assert (good["quantity"] > 0).all()

    raw.to_csv("raw_sales.csv", index=False)
    good.to_csv("clean_sales.csv", index=False)
    rejected.to_csv("rejected_rows.csv", index=False)

    by_city = good.groupby("city")["total"].sum().sort_values(ascending=False)
    by_product = good.groupby("product")["total"].sum().sort_values(ascending=False)
    report = "\n".join([
        f"Raw rows: {len(raw)}",
        f"Duplicates removed: {raw.duplicated().sum()}",
        f"Rejected (bad quantity): {len(rejected)}",
        f"Clean rows: {len(good)}",
        "", "Sales by city (EGP):", by_city.to_string(),
        "", "Sales by product (EGP):", by_product.to_string(),
    ])
    with open("report.txt", "w") as f:
        f.write(report + "\n")
    print(report)
