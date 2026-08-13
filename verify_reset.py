import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / 'src'))

from app.main import reset_database_for_new_run

reset_database_for_new_run()
print('RESET_OK')
