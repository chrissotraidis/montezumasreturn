"""Key-only secret gem probe with the portable route's platform waits."""
from fixtures.temple_n64 import N64Temple
from fixtures.temple_secret_gem import SecretGem
class N64SecretGem(N64Temple):
    play=SecretGem.play
control=N64SecretGem().control
