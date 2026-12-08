import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY")

    if not SECRET_KEY:
        if os.environ.get("VERCEL"):
            raise RuntimeError(
                "SECRET_KEY must be configured in Vercel environment variables."
            )

        SECRET_KEY = "rice-farm-development-key"

    DATABASE_URL = os.environ.get("DATABASE_URL")

    DATABASE = os.environ.get(
        "DATABASE_PATH",
        os.path.join(BASE_DIR, "database", "rice_farm.db")
    )

    EXPORT_FOLDER = os.path.join(BASE_DIR, "exports")

    TESTING = False
