import pytest

from sova.html_text import extract_main_text, clean_block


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
EXTRACTED_TEXT = """Обсерватория «Север»
Основана в 1912 году.
Коллекция
Фото & карты доступны здесь."""

clean_block_params = [
    ("  В\xa0\t1912 году.[23] ", "В 1912 году."),
    ("Архив[1][2]  открыт", "Архив открыт"),
    ("Ёж [архив] [1, 2]", "Ёж [архив] [1, 2]"),
    (" \n[7] ", "")
]
extract_main_text_params = [
    ("<main><p>А<br>Б</p><p>В</p></main>", "А Б\nВ"),
    ("<body><nav><p>Меню</p></nav><p>Текст</p></body>", "Текст"),
    ("<p>теле<b>скоп</b>!</p>", "телескоп!"),
    ("<aside><article><p>Шум</p></article></aside><main><p>Факт</p></main>", "Факт"),
    ("<article><p>[1]</p></article><p>Лишнее</p>", ""),
    ("", "")
]


@pytest.mark.parametrize("html, expected", clean_block_params)
def test_clean_block(html, expected):
    assert clean_block(html) == expected


def test_extract_main_text_from_page():
    assert extract_main_text(PAGE) == EXTRACTED_TEXT


@pytest.mark.parametrize("html, expected", extract_main_text_params)
def test_extract_main_text(html, expected):
    assert extract_main_text(html) == expected