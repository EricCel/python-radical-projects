import decimal as de
import functools as ft
import typing as tp

thde = [',', '.']
ThChars = tp.Literal[',', '.']

BoolInt = tp.TypeAlias = int
BoolInts = tp.TypeAlias = tp.Sequence[BoolInt]
Present = tp.TypeAlias = str
SelfTransTable = tp.TypeAlias = dict[tp.Any, tp.Any]
PriceType = tp.TypeAlias = str
Monetary = tp.TypeAlias = int|float|de.Decimal
Currency = tp.TypeAlias = str

def boolint(condition: bool) -> BoolInt:
    return int(hex(condition)[-1])

def boolints(*conditionals: bool) -> tp.Sequence[BoolInt]:
    return [boolint(p) for p in conditionals]

def prioritary(char: str, q: int) -> Present:
    return char * (1 - q)

def dependant(char: str, q1: int, q2) -> Present:
    return char * (0 + q2 - q1)

def general(char: str, q: int) -> Present:
    return char * q

def self_table(text: str, it: tp.Sequence) -> SelfTransTable:
    return text.maketrans({i:j for i, j in zip(it, it[::-1])})

def change_thde(formated) -> str:
    return formated.translate(self_table(formated, thde))

def change_thde_check(formated, thousand) -> str:
    return formated if thousand == ',' else change_thde(formated)

def sintax_price(formated: str, currency: Currency, *vb: BoolInt) -> str:
    return prioritary(currency, vb[0]) + dependant(' ', vb[0], vb[1]) + formated + general(' ', vb[1]) + general(currency, vb[0])

def process_price(price: str, currency: Currency, space: bool, at_last: bool, thousand: str) -> str:
    cq, sq = boolints(at_last, space)
    formated = change_thde_check(price, thousand)
    return sintax_price(formated, currency, cq, sq)

@ft.singledispatch
def in_price(price, currency, space, at_last, thousand):
    return f'0,0 $'

@in_price.register
def x(price: Monetary, currency: Currency, space: bool, at_last: bool, thousand: ThChars) -> PriceType:
    thousand = ',' if thousand not in thde else thousand
    return process_price(f'{price:,.2f}', currency, space, at_last, thousand)

my_price_1 = in_price(1222.76, '$', True, True, '.')
my_price_2 = in_price(1222.76, '$', True, False, '.')
my_price_3 = in_price(1222.76, '$', False, False, '.')
my_price_4 = in_price(1222.76, '$', False, True, ',')

print(my_price_1)
print(my_price_2)
print(my_price_3)
print(my_price_4)