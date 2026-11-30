"""Print selected PDF checkpoints using the public package API."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from cnbu_la.apps.security import encode,avalanche_sha256
from cnbu_la.hill import encrypt,decrypt
from cnbu_la.systems import solve
from cnbu_la.modular import count_invertible_2x2

print('Hamming(7,4):',encode([1,0,1,1]))
print('Hill:',encrypt('HELP',[[3,3],[2,5]]),decrypt('HIAT',[[3,3],[2,5]]))
print('SHA-256 bit flip:',avalanche_sha256(b'CNBU101',0))
print('|GL2(F2)|, |GL2(F13)|:',count_invertible_2x2(2),count_invertible_2x2(13))
