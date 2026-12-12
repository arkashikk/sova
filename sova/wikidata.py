import json
from urllib.parse import urlencode

from sova.http_client import fetch_bytes\


WIKIDATA_API = "https://query.wikidata.org/sparql"


def run_sparql(query: str) -> list[dict]:
    params = {
        "query": query,
        "format": "json",
    }

    url = WIKIDATA_API + "?" + urlencode(params)

    body = fetch_bytes(url)
    data = json.loads(body)

    # Строки результата SELECT (results) находятся в bindings
    return data["results"]["bindings"]


def check_id(id: str, expected: str) -> bool:
    if not id.startswith(expected) or not id[1:].isdecimal() or not id[1:].isascii() or id[1] == '0':
        return False
    return True


def get_property(entity_id: str, property_id: str) -> list[str]:
    if not check_id(entity_id, "Q"):
        raise ValueError("Некорректный entity_id")
    if not check_id(property_id, "P"):
        raise ValueError("Некорректный property_id")

    query = f"""
    SELECT ?output ?outputLabel
    WHERE {{
        wd:{entity_id} wdt:{property_id} ?output
        
        SERVICE wikibase:label {{
            bd:serviceParam wikibase:language "ru,en".
        }}
    }}
    """

    results = run_sparql(query)
    res = []

    for result in results:
        if "outputLabel" in result:
            res.append(result["outputLabel"]["value"])
        else:
            res.append(result["output"]["value"])

    return res


if __name__ == "__main__":
    entity_id, property_id = input().split()
    print(*get_property(entity_id, property_id))
