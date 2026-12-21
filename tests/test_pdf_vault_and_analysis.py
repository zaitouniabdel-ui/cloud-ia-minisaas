"""Tests TDD — Upload/Download PDF securises, stockage isole, URL signees, tests PDF & isolation Option 1."""

from __future__ import annotations

import base64
import hashlib
import http.client
import importlib.util
import json
import sys
import tempfile
import threading
import time
import unittest
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_module(rel_path: str, module_name: str):
    spec = importlib.util.spec_from_file_location(module_name, ROOT / rel_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = mod
    spec.loader.exec_module(mod)
    return mod


def build_minimal_valid_pdf(text: str, title: str = "Facture Test CLIA", author: str = "CLIA ERP") -> bytes:
    """Construit un vrai fichier binaire PDF 1.4 valide avec xref, metadata /Info et flux texte."""
    safe_text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    stream_body = f"BT\n/F1 12 Tf\n72 720 Td\n({safe_text}) Tj\nET\n".encode("latin-1", errors="replace")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n"
        ),
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
        (
            f"5 0 obj\n<< /Length {len(stream_body)} >>\nstream\n".encode("ascii")
            + stream_body
            + b"endstream\nendobj\n"
        ),
        (
            f"6 0 obj\n<< /Title ({title}) /Author ({author}) /Producer (CLIA-PDF-Test) >>\nendobj\n"
        ).encode("latin-1", errors="replace"),
    ]

    buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(buf))
        buf.extend(obj)

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buf.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 6 0 R >>\n"
            f"startxref\n{xref_pos}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(buf)


def build_multipart_pdf(filename: str, content: bytes, content_type: str = "application/pdf") -> tuple[bytes, str]:
    boundary = "----CLIAPDFTestBoundary7MA4YWxkTrZu0gW"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")
    return body, f"multipart/form-data; boundary={boundary}"


class TestSecurePDFVaultUploadDownloadAndTesting(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp_dir = tempfile.TemporaryDirectory()
        cls.storage_root = Path(cls.tmp_dir.name) / "storage"
        cls.srv_mod = _load_module("services/api-gateway/local_server.py", "clia_local_srv_pdf")
        cls.httpd = cls.srv_mod.create_server("127.0.0.1", 0, storage_root=cls.storage_root)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.tmp_dir.cleanup()

    def _raw_req(
        self,
        method: str,
        path: str,
        token: str | None = None,
        body: bytes | None = None,
        content_type: str = "application/json",
    ) -> tuple[int, dict[str, str], bytes]:
        headers: dict[str, str] = {}
        if body is not None:
            headers["Content-Type"] = content_type
        if token:
            headers["Authorization"] = f"Bearer {token}"
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request(method, path, body=body, headers=headers)
            resp = conn.getresponse()
            raw = resp.read()
            resp_headers = {k.lower(): v for k, v in resp.getheaders()}
            return resp.status, resp_headers, raw
        finally:
            conn.close()

    def _json_req(
        self,
        method: str,
        path: str,
        token: str | None = None,
        payload: dict | None = None,
    ) -> tuple[int, dict]:
        raw_body = json.dumps(payload).encode("utf-8") if payload is not None else None
        code, headers, raw = self._raw_req(method, path, token=token, body=raw_body, content_type="application/json")
        data = json.loads(raw.decode("utf-8")) if raw and "application/json" in headers.get("content-type", "") else {}
        return code, data

    def _login(self, login: str, password: str = "1234") -> dict:
        code, data = self._json_req("POST", "/api/v1/auth/login", payload={"login": login, "password": password})
        self.assertEqual(code, 200, f"Login failed for {login}: {data}")
        return data

    def test_upload_validation_rejects_non_pdf_corrupt_and_oversize_files(self) -> None:
        ee_user = self._login("sanae.benali@societe-ee.ma")
        tok = ee_user["access_token"]

        # 1. Rejet sans authentification (401)
        valid_pdf = build_minimal_valid_pdf("Facture FAC-2026-5000 Total TTC 12000 MAD")
        mp_body, mp_ct = build_multipart_pdf("facture.pdf", valid_pdf)
        code, _, _ = self._raw_req("POST", "/api/v1/pdfs/upload", body=mp_body, content_type=mp_ct)
        self.assertEqual(code, 401)

        # 2. Rejet mauvais MIME type (text/plain)
        bad_mp, bad_ct = build_multipart_pdf("fake.pdf", b"%PDF-1.4\n%%EOF\n", content_type="text/plain")
        code, _, _ = self._raw_req("POST", "/api/v1/pdfs/upload", token=tok, body=bad_mp, content_type=bad_ct)
        self.assertIn(code, (400, 415))

        # 3. Rejet faux PDF (faux magic bytes / corrompu)
        fake_mp, fake_ct = build_multipart_pdf("malware.pdf", b"NOT A REAL PDF FILE", content_type="application/pdf")
        code, _, _ = self._raw_req("POST", "/api/v1/pdfs/upload", token=tok, body=fake_mp, content_type=fake_ct)
        self.assertEqual(code, 400)

        # 4. Rejet fichier trop volumineux (> 5 MiB)
        huge_pdf = b"%PDF-1.4\n" + (b"A" * (5 * 1024 * 1024 + 2048)) + b"\n%%EOF\n"
        big_mp, big_ct = build_multipart_pdf("huge.pdf", huge_pdf, content_type="application/pdf")
        code, _, _ = self._raw_req("POST", "/api/v1/pdfs/upload", token=tok, body=big_mp, content_type=big_ct)
        self.assertIn(code, (400, 413))

    def test_upload_storage_layout_checksum_presigned_download_and_direct_path_blocked(self) -> None:
        ee_owner = self._login("sanae.benali@societe-ee.ma")
        tok = ee_owner["access_token"]
        owner_uid = ee_owner["user"]["id"]

        pdf_bytes = build_minimal_valid_pdf(
            "Facture fournisseur FAC-2026-7788 ICE 001528941000042 Montant HT 25000 MAD TVA 20% Total TTC 30000 MAD",
            title="Facture Fournisseur E&E",
            author="Sanae Benali",
        )
        expected_sha = hashlib.sha256(pdf_bytes).hexdigest()

        # Upload reel en multipart/form-data (comme un navigateur)
        mp_body, mp_ct = build_multipart_pdf("../evil/facture_ee_7788.pdf", pdf_bytes)
        code, _, raw = self._raw_req("POST", "/api/v1/pdfs/upload", token=tok, body=mp_body, content_type=mp_ct)
        self.assertEqual(code, 201)
        doc = json.loads(raw.decode("utf-8"))

        # Metadonnees strictement liees a (document_id, user_id, company_id) + SHA-256
        doc_id = doc["document_id"]
        uuid.UUID(doc_id)
        self.assertEqual(doc["user_id"], owner_uid)
        self.assertEqual(doc["company_id"], "societe-ee")
        self.assertEqual(doc["tenant_id"], "societe-ee")
        self.assertEqual(doc["filename"], "facture_ee_7788.pdf")
        self.assertEqual(doc["mime_type"], "application/pdf")
        self.assertEqual(doc["size_bytes"], len(pdf_bytes))
        self.assertEqual(doc["sha256_checksum"], expected_sha)
        self.assertEqual(doc["storage_path"], f"/storage/societe-ee/{owner_uid}/{doc_id}.pdf")

        # Fichier physiquement stocke dans storage/{company_id}/{user_id}/{document_id}.pdf
        expected_file = self.storage_root / "societe-ee" / owner_uid / f"{doc_id}.pdf"
        self.assertTrue(expected_file.exists())
        self.assertEqual(expected_file.read_bytes(), pdf_bytes)

        # Interdiction stricte de tout acces direct public au chemin /storage/...
        c_pub, _, _ = self._raw_req("GET", f"/storage/societe-ee/{owner_uid}/{doc_id}.pdf", token=tok)
        self.assertIn(c_pub, (403, 404))

        # Telechargement authentifie direct (Bearer JWT)
        c_dl, hdrs_dl, dl_bytes = self._raw_req("GET", f"/api/v1/pdfs/{doc_id}/download", token=tok)
        self.assertEqual(c_dl, 200)
        self.assertEqual(hdrs_dl.get("content-type"), "application/pdf")
        self.assertEqual(hdrs_dl.get("x-document-sha256"), expected_sha)
        self.assertEqual(dl_bytes, pdf_bytes)

        # Telechargement via URL signee temporaire (presigned URL)
        c_pre, pre = self._json_req("POST", f"/api/v1/pdfs/{doc_id}/presign", token=tok, payload={"ttl_seconds": 60})
        self.assertEqual(c_pre, 200)
        self.assertIn("download_url", pre)
        self.assertIn("sig=", pre["download_url"])

        c_sig, hdrs_sig, sig_bytes = self._raw_req("GET", pre["download_url"])
        self.assertEqual(c_sig, 200)
        self.assertEqual(hdrs_sig.get("content-type"), "application/pdf")
        self.assertEqual(sig_bytes, pdf_bytes)

        # URL signee alteree -> refusee (401/403)
        tampered_url = pre["download_url"] + "x"
        c_tamp, _, _ = self._raw_req("GET", tampered_url)
        self.assertIn(c_tamp, (401, 403))

        # URL signee expiree -> refusee (401/403)
        c_exp_pre, exp_pre = self._json_req("POST", f"/api/v1/pdfs/{doc_id}/presign", token=tok, payload={"ttl_seconds": 1})
        self.assertEqual(c_exp_pre, 200)
        time.sleep(1.2)
        c_exp, _, _ = self._raw_req("GET", exp_pre["download_url"])
        self.assertIn(c_exp, (401, 403))

    def test_option1_strict_isolation_owner_and_company_supervisor_only(self) -> None:
        # Owner (tenant_user E&E)
        owner = self._login("sanae.benali@societe-ee.ma")
        # Autre tenant_user dans la MEME entreprise (E&E) -> DOIT etre bloque (403, Option 1)
        colleague_std = self._login("rachid.bennani@societe-ee.ma")
        # Superviseur compliance/finops dans la MEME entreprise (E&E) -> DOIT etre autorise (Option 1)
        company_sup = self._login("karim.tazi@societe-ee.ma")
        # Superviseur d'une AUTRE entreprise (Telecom A) -> DOIT etre bloque (403, isolation stricte)
        other_company_sup = self._login("nadia.idrissi@telecom-a.ma")

        pdf_bytes = build_minimal_valid_pdf(
            "Contrat confidentiel CIN BK458921 IBAN MA64011519000001205000534921 Montant TTC 9500 MAD",
            title="Contrat Confidentiel E&E",
        )
        c_up, doc = self._json_req(
            "POST",
            "/api/v1/pdfs/upload",
            token=owner["access_token"],
            payload={
                "filename": "contrat_confidentiel_ee.pdf",
                "mime_type": "application/pdf",
                "content_base64": base64.b64encode(pdf_bytes).decode("ascii"),
            },
        )
        self.assertEqual(c_up, 201)
        doc_id = doc["document_id"]

        # 1. Listing : proprietaire voit son PDF, superviseur E&E le voit, collegue standard E&E NE le voit PAS, Telecom A NE le voit PAS
        c_l1, l_owner = self._json_req("GET", "/api/v1/pdfs", token=owner["access_token"])
        self.assertEqual(c_l1, 200)
        self.assertTrue(any(d["document_id"] == doc_id for d in l_owner["documents"]))

        c_l2, l_sup = self._json_req("GET", "/api/v1/pdfs", token=company_sup["access_token"])
        self.assertEqual(c_l2, 200)
        self.assertTrue(any(d["document_id"] == doc_id for d in l_sup["documents"]))

        c_l3, l_col = self._json_req("GET", "/api/v1/pdfs", token=colleague_std["access_token"])
        self.assertEqual(c_l3, 200)
        self.assertFalse(any(d["document_id"] == doc_id for d in l_col["documents"]))

        c_l4, l_other = self._json_req("GET", "/api/v1/pdfs", token=other_company_sup["access_token"])
        self.assertEqual(c_l4, 200)
        self.assertFalse(any(d["document_id"] == doc_id for d in l_other["documents"]))

        # 2. Download, presign & test run : bloques en 403 pour collegue standard E&E ET pour Telecom A
        for forbidden_tok, label in (
            (colleague_std["access_token"], "colleague_same_company_tenant_user"),
            (other_company_sup["access_token"], "supervisor_other_company"),
        ):
            c_dl, _, _ = self._raw_req("GET", f"/api/v1/pdfs/{doc_id}/download", token=forbidden_tok)
            self.assertEqual(c_dl, 403, f"Download devrait etre 403 pour {label}")

            c_pr, _ = self._json_req("POST", f"/api/v1/pdfs/{doc_id}/presign", token=forbidden_tok, payload={})
            self.assertEqual(c_pr, 403, f"Presign devrait etre 403 pour {label}")

            c_run, _ = self._json_req(
                "POST",
                f"/api/v1/pdfs/{doc_id}/tests/run",
                token=forbidden_tok,
                payload={"tests": ["structure", "extraction", "compliance", "integrity"]},
            )
            self.assertEqual(c_run, 403, f"Test run devrait etre 403 pour {label}")

        # 3. Proprietaire execute les 4 tests sur son PDF -> 200 + rapport lie a (document_id, user_id, company_id)
        c_run_ok, report = self._json_req(
            "POST",
            f"/api/v1/pdfs/{doc_id}/tests/run",
            token=owner["access_token"],
            payload={"tests": ["integrity", "structure", "extraction", "compliance"]},
        )
        self.assertEqual(c_run_ok, 200)
        report_id = report["report_id"]
        uuid.UUID(report_id)
        self.assertEqual(report["document_id"], doc_id)
        self.assertEqual(report["user_id"], owner["user"]["id"])
        self.assertEqual(report["company_id"], "societe-ee")
        self.assertEqual(report["tenant_id"], "societe-ee")
        self.assertEqual(report["checks"]["integrity"]["status"], "PASS")
        self.assertEqual(report["checks"]["structure"]["status"], "PASS")
        self.assertEqual(report["checks"]["structure"]["page_count"], 1)
        self.assertIn("BK458921", report["checks"]["extraction"]["extracted_text"])
        self.assertEqual(report["checks"]["extraction"]["metadata"]["title"], "Contrat Confidentiel E&E")
        self.assertTrue(report["checks"]["compliance"]["pii_detected"])
        self.assertEqual(report["checks"]["compliance"]["sensitivity_level"], "C3")

        # 4. Superviseur de la MEME entreprise peut telecharger le PDF, lancer un test et telecharger le rapport
        c_sup_dl, _, _ = self._raw_req("GET", f"/api/v1/pdfs/{doc_id}/download", token=company_sup["access_token"])
        self.assertEqual(c_sup_dl, 200)

        c_sup_rep, sup_rep_bytes_hdr, sup_rep_bytes = self._raw_req(
            "GET", f"/api/v1/pdfs/tests/{report_id}/download", token=company_sup["access_token"]
        )
        self.assertEqual(c_sup_rep, 200)
        self.assertIn("application/json", sup_rep_bytes_hdr.get("content-type", ""))
        parsed_rep = json.loads(sup_rep_bytes.decode("utf-8"))
        self.assertEqual(parsed_rep["report_id"], report_id)
        self.assertEqual(parsed_rep["company_id"], "societe-ee")

        # 5. Telechargement du rapport via URL signee + blocage 403 pour collegue standard et autre entreprise
        c_rpre, rpre = self._json_req("POST", f"/api/v1/pdfs/tests/{report_id}/presign", token=owner["access_token"], payload={})
        self.assertEqual(c_rpre, 200)
        c_rdl, _, rdl_bytes = self._raw_req("GET", rpre["download_url"])
        self.assertEqual(c_rdl, 200)
        self.assertEqual(json.loads(rdl_bytes.decode("utf-8"))["report_id"], report_id)

        for forbidden_tok, label in (
            (colleague_std["access_token"], "colleague_same_company_tenant_user"),
            (other_company_sup["access_token"], "supervisor_other_company"),
        ):
            c_rd, _, _ = self._raw_req("GET", f"/api/v1/pdfs/tests/{report_id}/download", token=forbidden_tok)
            self.assertEqual(c_rd, 403, f"Report download devrait etre 403 pour {label}")
            c_rp, _ = self._json_req("POST", f"/api/v1/pdfs/tests/{report_id}/presign", token=forbidden_tok, payload={})
            self.assertEqual(c_rp, 403, f"Report presign devrait etre 403 pour {label}")

    def test_postgres_rls_sql_and_demo_portal_include_secure_pdf_vault(self) -> None:
        sql = (ROOT / "infra/data/postgres/01_schema_rls.sql").read_text(encoding="utf-8")
        for table in ("pdf_documents", "pdf_test_reports"):
            self.assertIn(f"CREATE TABLE IF NOT EXISTS {table}", sql)
            self.assertRegex(sql, rf"ALTER TABLE {table}\s+ENABLE ROW LEVEL SECURITY;")
            self.assertRegex(sql, rf"ALTER TABLE {table}\s+FORCE\s+ROW LEVEL SECURITY;")
        self.assertIn("sha256_checksum", sql)
        self.assertIn("storage_path", sql)

        code, _, html_raw = self._raw_req("GET", "/demo")
        self.assertEqual(code, 200)
        html = html_raw.decode("utf-8")
        self.assertIn('id="tab-pdfs"', html)
        self.assertIn('id="pdf-file-input"', html)
        self.assertIn("/api/v1/pdfs/upload", html)
        self.assertIn("/tests/run", html)
        self.assertIn("/presign", html)

    def test_committed_branded_sample_pdfs_upload_extract_and_classify_per_company(self) -> None:
        manifest_path = ROOT / "data/sample_pdfs/manifest.json"
        self.assertTrue(manifest_path.exists(), "manifest.json des PDF de test manquant.")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertEqual(manifest["total_files"], 12)

        # Provisionne cabinet-audit-c pour tester aussi les 3 PDF du 4e locataire
        adm = self._login("admin@clia-platform.ma")
        c_ob, _ = self._json_req(
            "POST",
            "/api/v1/tenants/onboard",
            token=adm["access_token"],
            payload={
                "tenant_id": "cabinet-audit-c",
                "name": "Cabinet Audit C",
                "sector": "Audit & Expertise Comptable",
                "cost_center": "cc-audit-01",
                "monthly_budget_usd": 15.0,
            },
        )
        self.assertIn(c_ob, (200, 400))

        logins_by_company = {
            "societe-ee": "sanae.benali@societe-ee.ma",
            "telecom-a": "youssef.amrani@telecom-a.ma",
            "restaurant-b": "omar.chraibi@restaurant-b.ma",
            "cabinet-audit-c": "anis.boudali@cabinet-audit-c.ma",
        }
        tokens = {cid: self._login(login)["access_token"] for cid, login in logins_by_company.items()}

        for entry in manifest["documents"]:
            cid = entry["company_id"]
            pdf_path = ROOT / entry["relative_path"]
            self.assertTrue(pdf_path.exists(), f"PDF de test manquant : {pdf_path}")
            raw_pdf = pdf_path.read_bytes()
            self.assertEqual(hashlib.sha256(raw_pdf).hexdigest(), entry["sha256"])

            mp_body, mp_ct = build_multipart_pdf(entry["filename"], raw_pdf)
            c_up, _, raw_resp = self._raw_req(
                "POST",
                "/api/v1/pdfs/upload",
                token=tokens[cid],
                body=mp_body,
                content_type=mp_ct,
            )
            self.assertEqual(c_up, 201, f"Echec upload {entry['filename']}: {raw_resp!r}")
            doc = json.loads(raw_resp.decode("utf-8"))
            self.assertEqual(doc["company_id"], cid)
            self.assertEqual(doc["sha256_checksum"], entry["sha256"])

            c_run, rep = self._json_req(
                "POST",
                f"/api/v1/pdfs/{doc['document_id']}/tests/run",
                token=tokens[cid],
                payload={"tests": ["integrity", "structure", "extraction", "compliance"]},
            )
            self.assertEqual(c_run, 200)
            self.assertEqual(rep["checks"]["integrity"]["status"], "PASS")
            self.assertEqual(rep["checks"]["structure"]["status"], "PASS")
            self.assertEqual(rep["checks"]["extraction"]["status"], "PASS")
            self.assertTrue(rep["checks"]["extraction"]["metadata"].get("title"))

            comp = rep["checks"]["compliance"]
            if entry["is_pii"]:
                self.assertTrue(comp["pii_detected"], f"PII attendue sur {entry['filename']}")
                self.assertEqual(comp["sensitivity_level"], "C3")
                self.assertEqual(comp["remediation_action"], "QUARANTINE")
                self.assertEqual(rep["overall_status"], "WARN")
            else:
                self.assertFalse(comp["pii_detected"], f"Faux positif PII sur {entry['filename']}: {comp}")
                self.assertEqual(comp["remediation_action"], "STORE_CLASSIFIED")
                self.assertEqual(rep["overall_status"], "PASS")


if __name__ == "__main__":
    unittest.main()
