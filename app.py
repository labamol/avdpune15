from pathlib import Path

# Let this ASGI entry point coexist with the application package named app.
__path__ = [str(Path(__file__).with_name("app"))]

from app.main import app
