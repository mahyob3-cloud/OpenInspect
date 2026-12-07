import os


DATABASE_URL = os.getenv("OPENINSPECT_DATABASE_URL", "sqlite:///./openinspect.db")
API_PREFIX = os.getenv("OPENINSPECT_API_PREFIX", "/api/v1")
