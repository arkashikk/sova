import json
from urllib.parse import urlencode

from sova.http_client import fetch_bytes


WIKI_API = "https://ru.wikipedia.org/w/api.php"


def wiki_get(params: dict) -> dict:
    query = {
        "action": "query",
        "format": "json",
        "formatversion": 2,
        **params,
    }

    url = WIKI_API + "?" + urlencode(query)

    body = fetch_bytes(url)

    data = json.loads(body)

    if "error" in data:
        raise RuntimeError(data["error"])

    return data


def search_articles(query: str, limit: int = 5) -> list[dict]:
    if query.strip() == "":
        raise ValueError("Пустой запрос")
    if not (1 <= limit <= 10):
        raise ValueError("Некорректный limit: требуется значение от 1 до 10")

    results = wiki_get({
        "list": "search",
        "srsearch": query,
        "srlimit": limit,
        "srnamespace": 0,
    })

    articles = []

    for result in results["query"]["search"]:
        articles.append({"pageid": result["pageid"], "title": result["title"]})

    return articles


def get_article(pageid: int, intro_only: bool = True) -> dict:
    props = {
        "pageids": pageid,
        "prop": "extracts|info|pageprops",
        "explaintext": 1,
        "inprop": "url",
        "ppprop": "wikibase_item",
    }
    if intro_only:
        props["exintro"] = 1

    result = wiki_get(props)["query"]["pages"]

    if len(result) == 0 or "missing" in result[0]:
        raise ValueError("Запрашиваемой страницы не существует, проверьте id")

    result = result[0]

    pageprops = result.get("pageprops", None)
    wikidata_id = pageprops.get("wikibase_item", None) if pageprops else None

    article = {
        "pageid": result["pageid"],
        "title": result["title"],
        "text": result["extract"],
        "url": result["fullurl"],
        "wikidata_id": wikidata_id,
    }
    return article


if __name__ == "__main__":
    articles = search_articles("казанский университет", limit=3)

    if articles:
        article = get_article(articles[0]["pageid"])

        print(article["title"])
        print(article["url"])
        print(article["wikidata_id"])
        print(article["text"][:500])

        intro = get_article(articles[0]["pageid"], intro_only=True)
        full = get_article(articles[0]["pageid"], intro_only=False)

        print("Вступление:", len(intro["text"]))
        print("Полная статья:", len(full["text"]))
        print("Тексты совпадают:", intro["text"] == full["text"])
