import json
import re
from fastapi import FastAPI, Query, Response
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

EMAIL = "23ds1000037@ds.study.iitm.ac.in"

with open("q-fastapi-llm-query.json") as f:
    DATA = json.load(f)


def normalize(s: str) -> str:
    return s.strip().lower()


def total_sales(product: str, city: str) -> int:
    return sum(
        r["sales"] for r in DATA
        if normalize(r["product"]) == normalize(product)
        and normalize(r["city"]) == normalize(city)
    )


def count_reps(region: str) -> int:
    return len(set(
        r["rep"] for r in DATA
        if normalize(r["region"]) == normalize(region)
    ))


def avg_sales(product: str, region: str) -> float:
    rows = [
        r["sales"] for r in DATA
        if normalize(r["product"]) == normalize(product)
        and normalize(r["region"]) == normalize(region)
    ]
    return sum(rows) / len(rows) if rows else 0.0


def highest_sale_date(rep: str, city: str) -> str:
    rows = [
        r for r in DATA
        if normalize(r["rep"]) == normalize(rep)
        and normalize(r["city"]) == normalize(city)
    ]
    return max(rows, key=lambda r: r["sales"])["date"] if rows else ""


def parse_and_answer(q: str):
    q_lower = q.strip().lower()

    m = re.match(r"what is the total sales of (.+?) in (.+?)\??$", q_lower)
    if m:
        return total_sales(m.group(1).strip(), m.group(2).strip())

    m = re.match(r"how many sales reps are there in (.+?)\??$", q_lower)
    if m:
        return count_reps(m.group(1).strip())

    m = re.match(r"what is the average sales for (.+?) in (.+?)\??$", q_lower)
    if m:
        return avg_sales(m.group(1).strip(), m.group(2).strip())

    m = re.match(r"on what date did (.+?) make the highest sale in (.+?)\??$", q_lower)
    if m:
        return highest_sale_date(m.group(1).strip(), m.group(2).strip())

    return "Unable to answer"


@app.get("/query")
def query_endpoint(q: str = Query(...), response: Response = None):
    answer = parse_and_answer(q)
    response.headers["X-Email"] = EMAIL
    return {"answer": answer}