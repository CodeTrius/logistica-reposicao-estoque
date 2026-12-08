"""Compara revisão semanal e ponto de pedido com demanda observada na Olist."""
import argparse
from collections import Counter
import math
from pathlib import Path
from zipfile import ZipFile
import json
import pandas as pd


def simulate(demand, rate, lead, weekly):
    if len(demand) == 0:
        raise ValueError("A demanda deve conter ao menos um dia.")
    if isinstance(lead, bool) or not isinstance(lead, int) or lead < 1:
        raise ValueError("O prazo deve ser um número inteiro positivo de dias.")
    if not math.isfinite(rate) or rate < 0:
        raise ValueError("A taxa de demanda deve ser finita e não negativa.")
    if any(not math.isfinite(q) or q < 0 or int(q) != q for q in demand):
        raise ValueError("A demanda diária deve conter quantidades inteiras não negativas.")
    initial = math.ceil(rate * (lead + 7))
    threshold = math.ceil(rate * lead)
    inventory = initial
    pipeline = Counter()
    lost = received = stock_days = empty = 0
    for day, qty in enumerate(demand):
        arrival = pipeline.pop(day, 0)
        received += arrival
        inventory += arrival
        sold = min(qty, inventory)
        inventory -= sold
        lost += qty - sold
        empty += int(inventory == 0)
        stock_days += inventory
        position = inventory + sum(pipeline.values())
        review = day % 7 == 0 if weekly else position <= threshold
        if review and position < initial:
            pipeline[day + lead] += initial - position
    assert inventory == initial + received - (sum(demand) - lost)
    return empty, lost, stock_days / len(demand)


def build(path):
    with ZipFile(path) as z:
        items = pd.read_csv(z.open("olist_order_items_dataset.csv"))
        products = pd.read_csv(z.open("olist_products_dataset.csv"))
        orders = pd.read_csv(z.open("olist_orders_dataset.csv"))
    subset = products.loc[products.product_category_name.eq("utilidades_domesticas"), ["product_id"]]
    sales = items.merge(subset, validate="many_to_one", on="product_id").merge(
        orders.loc[orders.order_status.eq("delivered"), ["order_id","order_purchase_timestamp"]],
        on="order_id", validate="many_to_one")
    sales["dia"] = pd.to_datetime(sales.order_purchase_timestamp).dt.normalize()
    counts = sales.groupby(["dia","product_id"]).size().unstack(fill_value=0)
    train = counts.reindex(pd.date_range("2018-01-01","2018-03-31"), fill_value=0)
    test = counts.reindex(pd.date_range("2018-04-01","2018-06-30"), fill_value=0)
    ids = train.sum().sort_values(ascending=False,kind="stable").head(10).index
    result = {}
    for lead in (7,14):
        rows = []
        for sku in ids:
            demand = test[sku].astype(int).tolist()
            rate = train[sku].mean()
            for weekly in (True,False):
                days, lost, avg = simulate(demand, rate, lead, weekly)
                rows.append([sku[:8],"Semanal" if weekly else "Por saldo",sum(demand),days,lost,round(avg,2)])
        losses = [sum(r[4] for r in rows if r[1]==rule) for rule in ("Semanal","Por saldo")]
        result[f"{lead} dias"] = {"cards":[["Unidades observadas",sum(r[2] for r in rows[::2])],
                                      ["Perdas · semanal",losses[0]],["Perdas · por saldo",losses[1]]],"rows":rows}
    return result


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("olist_zip")
    data=build(parser.parse_args().olist_zip)
    (Path(__file__).parent/"docs/dados.json").write_text(json.dumps(data, ensure_ascii=False),encoding="utf8")
