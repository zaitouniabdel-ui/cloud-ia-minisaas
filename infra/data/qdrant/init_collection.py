"""Initialisation idempotente de la collection Qdrant hybride multi-tenant (CLIA-11).

Configure :
- Vecteurs denses (384d Cosine, modele multilingual-e5-small ONNX) + quantification scalaire INT8
- Vecteurs creux lexicaux (BM25 / IDF) pour la fusion Reciprocal Rank Fusion (RRF)
- Index payload tenant_id avec is_tenant=True (partitionnement physique/logique anti-fuite)
- Index booleen quarantined pour exclure les documents C3/PII de toute recherche RAG
"""

from __future__ import annotations

import os
from typing import Any


COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "saas_documents")
QDRANT_URL = os.getenv("QDRANT_URL", "http://qdrant.ai-platform.svc.cluster.local:6333")
DENSE_VECTOR_SIZE = int(os.getenv("DENSE_VECTOR_SIZE", "384"))


def build_collection_spec() -> dict[str, Any]:
    """Retourne la specification declarative de la collection Qdrant (testable hors-ligne)."""
    return {
        "collection_name": COLLECTION_NAME,
        "vectors_config": {
            "dense": {
                "size": DENSE_VECTOR_SIZE,
                "distance": "Cosine",
                "quantization_config": {
                    "scalar": {
                        "type": "int8",
                        "quantile": 0.99,
                        "always_ram": True,
                    }
                },
            }
        },
        "sparse_vectors_config": {
            "sparse": {
                "modifier": "idf",
            }
        },
        "hnsw_config": {
            "payload_m": 16,
            "m": 0,  # Active l'indexation HNSW par partition tenant_id uniquement
        },
        "payload_indexes": [
            {"field_name": "tenant_id", "field_schema": "keyword", "is_tenant": True},
            {"field_name": "quarantined", "field_schema": "bool"},
            {"field_name": "sensitivity_level", "field_schema": "keyword"},
            {"field_name": "domain_label", "field_schema": "keyword"},
        ],
    }


def apply_to_qdrant() -> None:
    """Applique la configuration sur le cluster Qdrant OSS (requiert qdrant-client)."""
    from qdrant_client import QdrantClient, models

    client = QdrantClient(url=QDRANT_URL)
    existing = {c.name for c in client.get_collections().collections}

    if COLLECTION_NAME not in existing:
        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config={
                "dense": models.VectorParams(
                    size=DENSE_VECTOR_SIZE,
                    distance=models.Distance.COSINE,
                    quantization_config=models.ScalarQuantization(
                        scalar=models.ScalarQuantizationConfig(
                            type=models.ScalarType.INT8,
                            quantile=0.99,
                            always_ram=True,
                        )
                    ),
                )
            },
            sparse_vectors_config={
                "sparse": models.SparseVectorParams(modifier=models.Modifier.IDF)
            },
            hnsw_config=models.HnswConfigDiff(payload_m=16, m=0),
        )
        print(f"[Qdrant] Collection '{COLLECTION_NAME}' creee avec succes.")
    else:
        print(f"[Qdrant] Collection '{COLLECTION_NAME}' deja presente.")

    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="tenant_id",
        field_schema=models.KeywordIndexParams(type="keyword", is_tenant=True),
    )
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="quarantined",
        field_schema=models.PayloadSchemaType.BOOL,
    )
    client.create_payload_index(
        collection_name=COLLECTION_NAME,
        field_name="sensitivity_level",
        field_schema=models.PayloadSchemaType.KEYWORD,
    )
    print("[Qdrant] Index payload multi-tenant (is_tenant=True) et quarantined actives.")


if __name__ == "__main__":
    apply_to_qdrant()
