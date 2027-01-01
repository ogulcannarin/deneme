'''Record store for the beekeeping program, assembled from one module per section.'''

from apiary_store_core import StoreCore
from apiary_store_debts import DebtsMixin
from apiary_store_honey import HoneyMixin
from apiary_store_hives import HivesMixin


class Store(HivesMixin, HoneyMixin, DebtsMixin, StoreCore):
    '''Hives, maintenance, harvests, sales and payments, saved to one JSON file.

    Sections live in apiary_store_hives, apiary_store_honey and apiary_store_debts;
    shared state and persistence live in apiary_store_core.
    '''
