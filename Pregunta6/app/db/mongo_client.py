"""MongoDB client isolated behind a small interface."""

try:
    from pymongo import MongoClient
except ImportError:  # pragma: no cover - reported by the UI
    MongoClient = None


class SpeciesMongoClient:
    def __init__(self, url: str):
        self.url = url

    def find_species(self, filters: dict) -> list[dict]:
        if MongoClient is None:
            raise RuntimeError("Falta pymongo.")
        client = MongoClient(self.url)
        try:
            collection = client["AquaLifeDocs"]["especies"]
            return list(collection.find(filters).sort("_id", 1).limit(100))
        finally:
            client.close()
