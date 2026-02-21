import os, sys, traceback
# Ensure project root is on sys.path when running this script directly
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from bot.db import Database
try:
    Database('bot.db').init()
    print('DB_INIT_OK')
except Exception as e:
    print('DB_INIT_ERROR', type(e).__name__, str(e))
    traceback.print_exc()
    sys.exit(1)
