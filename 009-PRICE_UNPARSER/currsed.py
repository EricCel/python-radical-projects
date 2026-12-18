import functools as fc
import numbers as nb
import re
import typing as tp

sign_pattern : re.Pattern[str] = re.compile(r'(?P<sign>[+-])', re.I)
currency_pattern : re.Pattern[str] = re.compile(r'(?P<currency>[^\d.,]*)', re.I)
number_pattern : re.Pattern[str] = re.compile(r'(?P<number>[0-9.,e]+)', re.I)

thde_chars : tp.Final = (',', '.')
avoidable_chars : tp.Final = ('', 'e')

thde_params = tp.Literal[',', '.']
mone_params = tp.Literal['int', 'float', 'decimal']

MonetaryConstructors : tp.TypeAlias = tp.Callable[[tp.Any], tp.Any]

BoolInt = tp.TypeAlias = int
BoolInts = tp.TypeAlias = tp.Sequence[BoolInt]

PresencyStr = tp.TypeAlias = str
SelfTable = tp.TypeAlias = dict[tp.Any, tp.Any]

Sign = tp.TypeAlias = str
Monetary = tp.TypeAlias = int|float
Currency = tp.TypeAlias = str

PriceStructure = tp.TypeAlias = tp.MutableMapping
PriceType = tp.TypeAlias = str

def boolints(*conditionals: bool) -> BoolInts:
    return [int(p) for p in conditionals]

def prioritary(char: str, q: int) -> PresencyStr:
    return char * (1 - q)

def dependant(char: str, q1: int, q2) -> PresencyStr:
    return char * (0 - q2 + q1)

def general(char: str, q: int) -> PresencyStr:
    return char * q

def self_table(text: str, it: tp.Sequence[str]) -> SelfTable:
    return text.maketrans({i:j for i, j in zip(it, it[::-1])})

def change_thde(formated: str) -> PriceType|str:
    return formated.translate(self_table(formated, thde_chars))

def change_thde_check(formated: str, thousand: str) -> PriceType|str:
    return formated if thousand == ',' else change_thde(formated)

def sintax_price(formated: str, currency: Currency, *vb: BoolInt) -> str:
    return prioritary(currency, vb[1]) + dependant(' ', vb[0], vb[1]) + formated + dependant(' ', vb[1], vb[0]) + general(currency, vb[1])

def process_price(price: str, currency: Currency, space: bool, at_last: bool, thousand: str) -> str:
    sq, cq = boolints(space, at_last)
    formated : PriceType|str = change_thde_check(price, thousand)
    return sintax_price(formated, currency, sq, cq)

@fc.singledispatch
def in_price(price: Monetary, currency: Currency, space: bool, at_last: bool, thousand: thde_params) -> PriceType:
    return f'0,0 $'

@fc.singledispatch
def _(price: Monetary, currency: Currency, space: bool, at_last: bool, thousand: thde_params) -> PriceType:
    thousand = ',' if thousand not in thde_chars else thousand
    return process_price(f'{price:,.2f}', currency, space, at_last, thousand)

def add_sign(splitted_price: PriceStructure) -> PriceStructure:
    if splitted_price.get('sign') is None:
        splitted_price['sign'] = '+'
    return splitted_price

def feed_elements(pattern: re.Pattern[str], category: str, price: PriceType, avoid: tp.Sequence[str]) -> tp.Mapping:
    obtained : tp.MutableMapping = {}
    for item in pattern.finditer(price):
            current = item.groupdict()
            if current[category] not in avoid:
                if isinstance(current[category], str):
                    current[category] = current[category].strip()
                obtained.update(current)
    return obtained

def structure_price(parts: tp.MutableMapping, price: PriceType) -> PriceStructure:
    patterns = [sign_pattern, currency_pattern, number_pattern]
    categories = ['sign', 'currency', 'number']
    for pattern, category in zip(patterns, categories):
        parts.update(feed_elements(pattern, category, price, avoidable_chars))
    return parts

def split_price(price: PriceType) -> PriceStructure:        
    return add_sign(structure_price({}, price))

def logic_purithousands(normal_fromsplited: str, flipped_fromsplited: str):
    if flipped_fromsplited[2] == ',':
        modified = flipped_fromsplited[0:2] + '.' + flipped_fromsplited[3:].replace(',', '').replace('.', '')
        normal_fromsplited = modified[::-1]
    return normal_fromsplited

def purify_thousands(splitted_price: PriceStructure) -> str:
    n_part = splitted_price['number']
    return logic_purithousands(n_part, n_part[::-1])

@fc.singledispatch
def out_price(price: PriceType, custom: MonetaryConstructors):
    return 0.0

@out_price.register
def _(price: PriceType, custom: int):
    normalized = purify_thousands((split_price(price)))
    return int(normalized[:-3])

@out_price.register
def _(price: PriceType, custom: float):
    normalized = purify_thousands((split_price(price)))
    return float(normalized)

@out_price.register
def _(price: PriceType, custom: tp.Callable[[tp.Any], nb.Number|tp.NoReturn]):
    normalized = purify_thousands((split_price(price)))
    return float(normalized)