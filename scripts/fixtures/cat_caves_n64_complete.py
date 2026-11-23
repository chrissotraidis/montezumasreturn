"""Continue the complete native route using the portable first-key controls."""
from fixtures.cat_caves_n64 import CatCavesN64
from fixtures.cat_caves_complete import CatCavesComplete


class CatCavesN64Complete(CatCavesN64,CatCavesComplete):
    pass


control=CatCavesN64Complete().control
