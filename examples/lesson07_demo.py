import json

from sova.wikipedia import search_articles, get_article
from sova.wikidata import get_property

def main():
    organisation = input("Введите название организации:\n")

    articles = search_articles(organisation)

    if not articles:
        return "К сожалению, по вашему запросу ничего не найдено."

    print("Найденные статьи:\n")
    for number, article in enumerate(articles, start=1):
        print(f"{number}. {article['title']}")

    while True:
        num = input("\nВыберите статью:\n")

        if not num.isdecimal() or not num.isascii() or int(num) < 1 or int(num) > len(articles):
            print("Некорректный номер статьи.")
            continue

        num = int(num)
        break

    chosen_article = articles[num - 1]
    result = {"title": chosen_article["title"]}

    full_article = get_article(chosen_article["pageid"])

    result["description"] = full_article["text"]

    if full_article["wikidata_id"] is not None:
        data = get_property(full_article["wikidata_id"], "P571")

        result["inception_dates"] = data

        result["wikidata_url"] = "https://www.wikidata.org/wiki/" + full_article["wikidata_id"]
    else:
        result["inception_dates"] = []
        result["wikidata_url"] = None

    result["wikipedia_url"] = full_article["url"]

    return result


if __name__ == "__main__":
    print(json.dumps(main(), ensure_ascii=False, indent=4))