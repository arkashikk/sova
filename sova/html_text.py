import re
from bs4 import BeautifulSoup


def clean_block(text: str) -> str:
    text = re.sub(r"\[[0-9]+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_main_text(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")

    unnecessary_tags = ["script", "style", "noscript", "nav", "aside", "footer", "form"]
    for tag in unnecessary_tags:
        for found in soup.find_all(tag):
            found.decompose()

    data = (
        soup.find("article")
        or soup.find("main")
        or soup.find("body")
        or soup
    )

    for br in data.find_all("br"):
        br.replace_with(" ")

    blocks = data.select("h1, h2, h3, p")
    result = []
    for block in blocks:
        block = clean_block(block.get_text())
        if block != "":
            result.append(block)

    return "\n".join(result)


if __name__ == "__main__":
    PAGE = """
    <html>
      <head><title>Сайт города</title></head>
      <body>
        <nav><p>Новости 2025</p></nav>
        <main>
          <p>Путеводитель</p>
          <article>
            <header><h1>Обсерватория «Север»</h1></header>
            <p>Основана&nbsp;в <b>1912</b> году.[1]</p>
            <aside><p>Реклама телескопов</p></aside>
            <h2>Коллекция</h2>
            <p>Фото &amp; карты доступны <a href="/map">здесь</a>.</p>
            <footer><p>Обновлено в 2024 году</p></footer>
          </article>
        </main>
      </body>
    </html>
    """
    print(extract_main_text(PAGE))