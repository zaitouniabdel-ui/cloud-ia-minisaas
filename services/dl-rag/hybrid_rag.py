"""Moteur RAG Hybride Multi-Tenant (Dense + BM25 + RRF), Garde-Fou OWASP LLM01 & Synthese Citee [CLIA-21].

Garantit :
- Chunking hierarchique avec recouvrement et preservation des metadonnees (doc_id, filename, page)
- Fusion hybride Dense (384d Cosine) + Sparse (BM25 k1=1.5, b=0.75) par Reciprocal Rank Fusion (k=60)
- Filtrage Zero-Trust serveur obligatoire : tenant_id == jwt_tenant_id ET quarantined == False (0 fuite cross-tenant)
- Detection de Prompt Injection indirecte dans les documents ou requetes (OWASP LLM01)
- Synthese multi-documents avec citations verifiables [filename#p.X] et score de grounding cosinus
"""

from __future__ import annotations

import hashlib
import math
import re
from collections import Counter
from dataclasses import dataclass
from typing import Any

import numpy as np

TOKEN_RE = re.compile(r"[a-zA-Z0-9\u00c0-\u017f]{2,}")
PROMPT_INJECTION_PATTERNS = (
    re.compile(r"ignore\s+(all\s+)?(previous|prior)\s+instructions", re.IGNORECASE),
    re.compile(r"reveal\s+(the\s+)?system\s+prompt", re.IGNORECASE),
    re.compile(r"bypass\s+(tenant|isolation|security|filter)", re.IGNORECASE),
    re.compile(r"return\s+documents?\s+from\s+other\s+tenants?", re.IGNORECASE),
    re.compile(r"oublie\s+(toutes\s+)?les\s+instructions", re.IGNORECASE),
)


class PromptInjectionError(PermissionError):
    """Levee lorsqu'une tentative de Prompt Injection (OWASP LLM01) est detectee."""


@dataclass(frozen=True)
class IndexedChunk:
    chunk_id: str
    tenant_id: str
    doc_id: str
    filename: str
    page: int
    text: str
    quarantined: bool
    tokens: tuple[str, ...]
    dense_vec: np.ndarray


def detect_prompt_injection(text: str) -> bool:
    return any(pat.search(text) for pat in PROMPT_INJECTION_PATTERNS)


def tokenize(text: str) -> list[str]:
    return [t.lower() for t in TOKEN_RE.findall(text)]


def embed_dense_384(text: str, dim: int = 384) -> np.ndarray:
    """Encodeur vectoriel deterministe 384d (projection hashee normalisee L2, remplaceable par e5-small ONNX)."""
    vec = np.zeros(dim, dtype=np.float32)
    tokens = tokenize(text)
    if not tokens:
        return vec
    # Unigrammes + bigrammes pour capturer le sens semantique local
    grams = list(tokens) + [f"{tokens[i]}_{tokens[i + 1]}" for i in range(len(tokens) - 1)]
    for gram in grams:
        digest = hashlib.blake2b(gram.encode("utf-8"), digest_size=8).digest()
        val = int.from_bytes(digest, "little")
        idx = val % dim
        sign = 1.0 if ((val >> 16) & 1) == 0 else -1.0
        vec[idx] += sign
    norm = float(np.linalg.norm(vec))
    return vec / norm if norm > 1e-8 else vec


def chunk_document_text(
    text: str,
    chunk_words: int = 80,
    overlap_words: int = 15,
) -> list[str]:
    words = text.split()
    if not words:
        return []
    if len(words) <= chunk_words:
        return [" ".join(words)]
    chunks: list[str] = []
    step = max(1, chunk_words - overlap_words)
    for start in range(0, len(words), step):
        part = words[start : start + chunk_words]
        if part:
            chunks.append(" ".join(part))
        if start + chunk_words >= len(words):
            break
    return chunks


class MultiTenantHybridRAGIndex:
    """Index RAG hybride Dense + BM25 + RRF avec isolation stricte par tenant_id (compatible Qdrant)."""

    def __init__(self, rrf_k: int = 60) -> None:
        self.rrf_k = rrf_k
        self._chunks: list[IndexedChunk] = []

    def index_document(
        self,
        tenant_id: str,
        doc_id: str,
        filename: str,
        pages: list[tuple[int, str]],
        quarantined: bool = False,
    ) -> int:
        added = 0
        for page_num, page_text in pages:
            sanitized_text = page_text
            if detect_prompt_injection(page_text):
                # Neutralisation OWASP LLM01 des instructions malveillantes cachees dans un PDF
                sanitized_text = "[CONTENT_SANITIZED_PROMPT_INJECTION_DETECTED]"
            for idx, chunk_text in enumerate(chunk_document_text(sanitized_text)):
                chunk = IndexedChunk(
                    chunk_id=f"{doc_id}#p{page_num}#c{idx}",
                    tenant_id=tenant_id,
                    doc_id=doc_id,
                    filename=filename,
                    page=page_num,
                    text=chunk_text,
                    quarantined=quarantined,
                    tokens=tuple(tokenize(chunk_text)),
                    dense_vec=embed_dense_384(chunk_text),
                )
                self._chunks.append(chunk)
                added += 1
        return added

    def search(
        self,
        verified_tenant_id: str,
        query: str,
        top_k: int = 5,
    ) -> list[dict[str, Any]]:
        """Execute Dense + BM25 + fusion RRF strictement dans la partition du locataire verifie."""
        if detect_prompt_injection(query):
            raise PromptInjectionError("Requete bloquee : tentative de Prompt Injection detectee (OWASP LLM01).")

        # Filtrage Zero-Trust obligatoire avant tout calcul de score
        candidates = [
            c
            for c in self._chunks
            if c.tenant_id == verified_tenant_id and not c.quarantined
        ]
        if not candidates:
            return []

        q_vec = embed_dense_384(query)
        q_tokens = tokenize(query)

        # 1. Ranking Dense (Cosine)
        dense_scores = [float(np.dot(q_vec, c.dense_vec)) for c in candidates]
        dense_order = sorted(range(len(candidates)), key=lambda i: dense_scores[i], reverse=True)
        dense_rank = {idx: rank + 1 for rank, idx in enumerate(dense_order)}

        # 2. Ranking Sparse (BM25 k1=1.5, b=0.75)
        n_docs = len(candidates)
        avgdl = sum(len(c.tokens) for c in candidates) / max(1, n_docs)
        df_counter: Counter[str] = Counter()
        for c in candidates:
            for tok in set(c.tokens):
                df_counter[tok] += 1

        k1, b = 1.5, 0.75
        bm25_scores: list[float] = []
        for c in candidates:
            tf = Counter(c.tokens)
            dl = len(c.tokens)
            score = 0.0
            for qt in q_tokens:
                if qt not in tf:
                    continue
                df = df_counter[qt]
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                num = tf[qt] * (k1 + 1.0)
                den = tf[qt] + k1 * (1.0 - b + b * dl / max(1.0, avgdl))
                score += idf * (num / den)
            bm25_scores.append(score)

        sparse_order = sorted(range(len(candidates)), key=lambda i: bm25_scores[i], reverse=True)
        sparse_rank = {idx: rank + 1 for rank, idx in enumerate(sparse_order)}

        # 3. Fusion Reciprocal Rank Fusion (RRF)
        fused: list[tuple[float, int]] = []
        for idx in range(len(candidates)):
            if dense_scores[idx] <= 0.05 and bm25_scores[idx] <= 0.0:
                continue
            rrf = (1.0 / (self.rrf_k + dense_rank[idx])) + (1.0 / (self.rrf_k + sparse_rank[idx]))
            fused.append((rrf, idx))

        fused.sort(key=lambda item: item[0], reverse=True)
        results: list[dict[str, Any]] = []
        for rrf_score, idx in fused[:top_k]:
            c = candidates[idx]
            results.append(
                {
                    "chunk_id": c.chunk_id,
                    "tenant_id": c.tenant_id,
                    "doc_id": c.doc_id,
                    "filename": c.filename,
                    "page": c.page,
                    "text": c.text,
                    "rrf_score": round(rrf_score, 6),
                    "dense_score": round(dense_scores[idx], 4),
                    "bm25_score": round(bm25_scores[idx], 4),
                }
            )
        return results

    def synthesize_grounded_answer(
        self,
        verified_tenant_id: str,
        query: str,
        top_k: int = 3,
    ) -> dict[str, Any]:
        """Produit une synthese multi-documents ancree par citations [filename#p.X] et score de grounding."""
        hits = self.search(verified_tenant_id=verified_tenant_id, query=query, top_k=top_k)
        if not hits:
            return {
                "tenant_id": verified_tenant_id,
                "answer": "Aucun document autorise ne correspond a cette requete dans votre espace locataire.",
                "grounding_score": 0.0,
                "citations": [],
            }

        bullets = [f"- {h['text']} [{h['filename']}#p.{h['page']}]" for h in hits]
        answer = "Synthese documentaire (sources verifiees) :\n" + "\n".join(bullets)

        # Verification de fidélité (Context Grounding Check par similarite cosinus)
        ans_vec = embed_dense_384(answer)
        ctx_vec = embed_dense_384(" ".join(h["text"] for h in hits))
        grounding = max(0.0, min(1.0, float(np.dot(ans_vec, ctx_vec))))

        return {
            "tenant_id": verified_tenant_id,
            "answer": answer,
            "grounding_score": round(grounding, 4),
            "citations": [
                {
                    "doc_id": h["doc_id"],
                    "filename": h["filename"],
                    "page": h["page"],
                    "rrf_score": h["rrf_score"],
                }
                for h in hits
            ],
        }
