from requests import get
from typing import Final, TypeAlias, Sequence

from bs4 import BeautifulSoup
from bs4.filter import SoupStrainer

BookType : TypeAlias =  dict[str, str|float]
BookValues : TypeAlias = list[str|int|float]

book_strainer : Final = SoupStrainer(['h1', 'p', 'td'], attrs={'class':['star-rating Zero',
                                                                      'star-rating One',
                                                                      'star-rating Two',
                                                                      'star-rating Three',
                                                                      'star-rating Four',
                                                                      'star-rating Five',
                                                                      False]})
book_info : Final = ('title',
                    'description',
                    'upc',
                    'product',
                    'price',
                    'tax price', 
                    'tax',
                    'stock',
                    'reviews', 
                    'rating')

def book_link(book_name:str) -> str:
    return f'https://books.toscrape.com/catalogue/{book_name}/index.html'

def book_obtainer(name: str) -> str:
    link : str = book_link(name)
    book_doc : str = get(link).text
    return book_doc

def book_parser(book_doc: str) -> BeautifulSoup:
    return BeautifulSoup(book_doc, 'html.parser', parse_only=book_strainer)

def book_content(parsed: BeautifulSoup) -> Sequence[str]:
    return list(parsed.stripped_strings)

def book_rating(parsed: BeautifulSoup) -> list[int]:
    return [len(parsed.find_all(class_="icon-star"))]

def book_prices(content: Sequence[str]) -> list[float|str]:
    return [float(i.lstrip('Â£')) if i[0] in 'Â£' else i for i in content]

def book_format(parsed: BeautifulSoup) -> BookValues:
    return list(book_prices(book_content(parsed)) + book_rating(parsed))

def book_builder(got: BookValues, obtained: Sequence[str]) -> BookType:
    return {k:v for k, v in zip(book_info, got) if k in obtained}

def book_properties(parsed: BeautifulSoup, obtained: Sequence[str]) -> BookType:
    got : BookValues = book_format(parsed)
    info : BookType = book_builder(got, obtained)
    return info

def get_info(book_name: str, obtained:Sequence[str] = book_info) -> BookType:
    book_doc : str = book_obtainer(book_name)
    book : BeautifulSoup = book_parser(book_doc)
    info : BookType = book_properties(book, obtained) 
    return info

book = 'a-light-in-the-attic_1000'
print(get_info(book, ['wrong', 'wrong']))
print(get_info(book, ['wrong', 'wrong']))
print(get_info(book, ['price', 'rating']))
print(get_info(book, ['tax price']))