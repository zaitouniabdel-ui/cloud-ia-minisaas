"""Tests TDD — 10 utilisateurs uniques par entreprise, auth mot de passe 1234 et isolation multi-tenant stricte."""

from __future__ import annotations

import http.client
import importlib.util
import json
import re
import sys
import threading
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


class TestMultiTenantUsersAndStrictIsolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.srv_mod = _load_module("services/api-gateway/local_server.py", "clia_local_srv_mt")
        cls.httpd = cls.srv_mod.create_server("127.0.0.1", 0)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def _req(
        self,
        method: str,
        path: str,
        token: str | None = None,
        body: dict | None = None,
    ) -> tuple[int, dict | str]:
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        payload = json.dumps(body).encode("utf-8") if body is not None else None
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request(method, path, body=payload, headers=headers)
            resp = conn.getresponse()
            raw = resp.read().decode("utf-8")
            ctype = resp.getheader("Content-Type", "")
            parsed: dict | str = json.loads(raw) if "application/json" in ctype and raw else raw
            return resp.status, parsed
        finally:
            conn.close()

    def _login(self, login: str, password: str = "1234") -> tuple[int, dict]:
        code, data = self._req("POST", "/api/v1/auth/login", body={"login": login, "password": password})
        self.assertIsInstance(data, dict)
        return code, data  # type: ignore[return-value]

    def test_ten_unique_users_per_seeded_company_with_uuid_and_password_1234(self) -> None:
        code, directory = self._req("GET", "/api/v1/auth/directory")
        self.assertEqual(code, 200)
        self.assertIsInstance(directory, dict)
        assert isinstance(directory, dict)

        # Le repertoire public ne doit jamais exposer de JWT ni de mots de passe / hashes
        dir_json = json.dumps(directory)
        self.assertNotIn("password_hash", dir_json)
        self.assertNotIn("access_token", dir_json)

        expected_tenants = ("societe-ee", "telecom-a", "restaurant-b")
        all_ids: set[str] = set()
        all_logins: set[str] = set()

        for tid in expected_tenants:
            company_entry = next((c for c in directory["companies"] if c["tenant_id"] == tid), None)
            self.assertIsNotNone(company_entry, f"Entreprise absente du repertoire : {tid}")
            assert company_entry is not None
            self.assertEqual(len(company_entry["users"]), 10, f"{tid} doit avoir exactement 10 utilisateurs")

            # Authentifie le premier utilisateur et verifie la liste filtree /api/v1/users + /api/v1/tenants/{tid}/users
            first_login = company_entry["users"][0]["login"]
            code_bad, _ = self._login(first_login, "wrong-password")
            self.assertEqual(code_bad, 401)

            code_ok, login_data = self._login(first_login, "1234")
            self.assertEqual(code_ok, 200)
            token = login_data["access_token"]
            self.assertEqual(login_data["user"]["tenant_id"], tid)
            self.assertEqual(login_data["user"]["company_id"], tid)
            self.assertNotIn("password", login_data["user"])
            self.assertNotIn("password_hash", login_data["user"])

            code_u, users_resp = self._req("GET", f"/api/v1/tenants/{tid}/users", token=token)
            self.assertEqual(code_u, 200)
            assert isinstance(users_resp, dict)
            self.assertEqual(users_resp["tenant_id"], tid)
            self.assertEqual(users_resp["count"], 10)
            self.assertEqual(len(users_resp["users"]), 10)

            for u in users_resp["users"]:
                # UUID valide et unique globalement
                parsed_uuid = uuid.UUID(u["id"])
                self.assertEqual(str(parsed_uuid), u["id"])
                self.assertNotIn(u["id"], all_ids, f"Doublon UUID detecte : {u['id']}")
                all_ids.add(u["id"])

                # Login distinct, format email entreprise, sans doublon global
                self.assertTrue(u["login"].endswith(f"@{tid}.ma"), f"Format login inattendu : {u['login']}")
                self.assertNotIn(u["login"].lower(), all_logins, f"Doublon login detecte : {u['login']}")
                all_logins.add(u["login"].lower())

                # Rattachement strict a l'entreprise
                self.assertEqual(u["tenant_id"], tid)
                self.assertEqual(u["company_id"], tid)
                self.assertNotIn("password", u)
                self.assertNotIn("password_hash", u)

                # Chaque utilisateur peut s'authentifier avec 1234 et recoit un JWT strictement lie a son id et tenant_id
                c_u, auth_u = self._login(u["login"], "1234")
                self.assertEqual(c_u, 200, f"Echec login 1234 pour {u['login']}")
                c_who, who = self._req("GET", "/api/v1/whoami", token=auth_u["access_token"])
                self.assertEqual(c_who, 200)
                assert isinstance(who, dict)
                self.assertEqual(who["user_id"], u["id"])
                self.assertEqual(who["login"], u["login"])
                self.assertEqual(who["tenant_id"], tid)
                self.assertEqual(who["company_id"], tid)

        self.assertEqual(len(all_ids), 30)
        self.assertEqual(len(all_logins), 30)

    def test_strict_cross_tenant_isolation_across_all_endpoints(self) -> None:
        # Connexion d'un admin FinOps de Societe E&E, d'un user standard E&E, et d'un admin Telecom A
        code_ee_adm, ee_adm = self._login("karim.tazi@societe-ee.ma", "1234")
        self.assertEqual(code_ee_adm, 200)
        ee_adm_tok = ee_adm["access_token"]

        code_ee_usr, ee_usr = self._login("sanae.benali@societe-ee.ma", "1234")
        self.assertEqual(code_ee_usr, 200)
        ee_usr_tok = ee_usr["access_token"]

        code_tel, tel_adm = self._login("nadia.idrissi@telecom-a.ma", "1234")
        self.assertEqual(code_tel, 200)
        tel_tok = tel_adm["access_token"]

        # 1. GET /api/v1/tenants ne renvoie QUE la propre entreprise du locataire (zero fuite des autres societes)
        code, ee_tenants = self._req("GET", "/api/v1/tenants", token=ee_adm_tok)
        self.assertEqual(code, 200)
        assert isinstance(ee_tenants, dict)
        self.assertEqual([t["tenant_id"] for t in ee_tenants["tenants"]], ["societe-ee"])

        code, tel_tenants = self._req("GET", "/api/v1/tenants", token=tel_tok)
        self.assertEqual(code, 200)
        assert isinstance(tel_tenants, dict)
        self.assertEqual([t["tenant_id"] for t in tel_tenants["tenants"]], ["telecom-a"])

        # 2. GET /api/v1/users ne renvoie QUE les 10 utilisateurs de sa propre entreprise
        code, ee_users = self._req("GET", "/api/v1/users", token=ee_usr_tok)
        self.assertEqual(code, 200)
        assert isinstance(ee_users, dict)
        self.assertEqual(ee_users["count"], 10)
        self.assertTrue(all(u["tenant_id"] == "societe-ee" for u in ee_users["users"]))

        # 3. Acces cross-tenant aux utilisateurs, contexte, forecast et documents -> HTTP 403
        for forbidden_path in (
            "/api/v1/tenants/telecom-a/users",
            "/api/v1/tenants/restaurant-b/users",
            "/api/v1/tenants/telecom-a/context",
            "/api/v1/tenants/telecom-a/finops/forecast",
        ):
            c_forb, _ = self._req("GET", forbidden_path, token=ee_adm_tok)
            self.assertEqual(c_forb, 403, f"Route cross-tenant non bloquee : {forbidden_path}")

        # 4. Documents Telecom A inaccessibles en lecture/commentaire/validation depuis Societe E&E
        code, tel_docs = self._req("GET", "/api/v1/documents", token=tel_tok)
        self.assertEqual(code, 200)
        assert isinstance(tel_docs, dict)
        tel_doc_id = tel_docs["documents"][0]["doc_id"]

        c_cmt, _ = self._req(
            "POST",
            f"/api/v1/documents/{tel_doc_id}/comments",
            token=ee_adm_tok,
            body={"text": "Tentative intrusion E&E"},
        )
        self.assertEqual(c_cmt, 403)

        c_val, _ = self._req("POST", f"/api/v1/documents/{tel_doc_id}/validate", token=ee_adm_tok, body={})
        self.assertEqual(c_val, 403)

        # 5. GET /api/v1/finops/overview : finops_admin ne voit QUE son entreprise, tenant_user -> 403
        c_ov_usr, _ = self._req("GET", "/api/v1/finops/overview", token=ee_usr_tok)
        self.assertEqual(c_ov_usr, 403)

        c_ov_adm, ov_ee = self._req("GET", "/api/v1/finops/overview", token=ee_adm_tok)
        self.assertEqual(c_ov_adm, 200)
        assert isinstance(ov_ee, dict)
        self.assertEqual([r["tenant_id"] for r in ov_ee["tenants"]], ["societe-ee"])

        # 6. POST /api/v1/finops/simulate-noisy-neighbor : cross-tenant bloque (403) et zero fuite de noms voisins
        c_sim_forb, _ = self._req(
            "POST",
            "/api/v1/finops/simulate-noisy-neighbor",
            token=ee_adm_tok,
            body={"target_tenant_id": "telecom-a", "anomaly_type": "NOISY_NEIGHBOR_CPU"},
        )
        self.assertEqual(c_sim_forb, 403)

        c_sim_own, sim_own = self._req(
            "POST",
            "/api/v1/finops/simulate-noisy-neighbor",
            token=ee_adm_tok,
            body={"target_tenant_id": "societe-ee", "anomaly_type": "NOISY_NEIGHBOR_CPU"},
        )
        self.assertEqual(c_sim_own, 200)
        assert isinstance(sim_own, dict)
        sim_text = json.dumps(sim_own)
        self.assertNotIn("telecom-a", sim_text)
        self.assertNotIn("restaurant-b", sim_text)

    def test_dynamic_onboarding_creates_ten_unique_isolated_users(self) -> None:
        code_adm, adm_login = self._login("admin@clia-platform.ma", "1234")
        self.assertEqual(code_adm, 200)
        admin_tok = adm_login["access_token"]

        code_ob, ob = self._req(
            "POST",
            "/api/v1/tenants/onboard",
            token=admin_tok,
            body={
                "tenant_id": "cabinet-zenith-d",
                "name": "Cabinet Zenith D",
                "sector": "Expertise Comptable",
                "cost_center": "cc-zenith-01",
                "monthly_budget_usd": 18.0,
            },
        )
        self.assertEqual(code_ob, 200)
        assert isinstance(ob, dict)
        members = ob["tenant"]["team_members"]
        self.assertEqual(len(members), 10)
        self.assertEqual(len({m["id"] for m in members}), 10)
        self.assertEqual(len({m["login"] for m in members}), 10)

        # Connexion d'un nouvel utilisateur provisionne avec 1234 + isolation totale
        new_login = members[0]["login"]
        c_new, new_auth = self._login(new_login, "1234")
        self.assertEqual(c_new, 200)
        new_tok = new_auth["access_token"]

        c_docs, docs = self._req("GET", "/api/v1/documents", token=new_tok)
        self.assertEqual(c_docs, 200)
        assert isinstance(docs, dict)
        self.assertEqual(docs["count"], 0)

        c_forb, _ = self._req("GET", "/api/v1/tenants/societe-ee/users", token=new_tok)
        self.assertEqual(c_forb, 403)

    def test_auth_rejects_company_id_mismatch_and_service_rejects_duplicates(self) -> None:
        auth = _load_module("services/api-gateway/app/auth.py", "clia_auth_mt")
        with self.assertRaises(auth.TenantAuthError):
            auth.extract_tenant_context(
                {
                    "sub": "karim.tazi@societe-ee.ma",
                    "tenant_id": "societe-ee",
                    "company_id": "telecom-a",
                    "cost_center": "cc-ee-01",
                    "realm_access": {"roles": ["tenant_user"]},
                }
            )

        svc_mod = _load_module("services/api-gateway/app/service.py", "clia_service_mt")
        svc = svc_mod.CLIAGatewayService()
        # Tenter d'enregistrer un login deja utilise par une autre entreprise doit lever ValueError
        with self.assertRaises(ValueError):
            svc.register_user(
                tenant_id="telecom-a",
                login="karim.tazi@societe-ee.ma",
                display_name="Doublon",
                title="Test",
                roles=["tenant_user"],
            )

    def test_postgres_rls_and_keycloak_realm_contain_10_unique_users_per_company(self) -> None:
        sql = (ROOT / "infra/data/postgres/01_schema_rls.sql").read_text(encoding="utf-8")
        self.assertIn("CREATE TABLE IF NOT EXISTS users", sql)
        self.assertRegex(sql, r"ALTER TABLE users\s+ENABLE ROW LEVEL SECURITY;")
        self.assertRegex(sql, r"ALTER TABLE users\s+FORCE\s+ROW LEVEL SECURITY;")
        self.assertIn("CREATE POLICY tenant_isolation_users ON users", sql)
        self.assertIn("login", sql)
        self.assertIn("password_hash", sql)

        for tid in ("societe-ee", "telecom-a", "restaurant-b"):
            matches = re.findall(rf"@[a-z0-9-]+\.ma", sql)
            tid_matches = [m for m in matches if m == f"@{tid}.ma"]
            self.assertEqual(len(tid_matches), 10, f"SQL RLS doit initialiser 10 utilisateurs pour {tid}")

        realm = json.loads((ROOT / "infra/data/keycloak/realm-clia-saas.json").read_text(encoding="utf-8"))
        self.assertIn("users", realm)
        kc_ids: set[str] = set()
        kc_usernames: set[str] = set()
        counts: dict[str, int] = {}

        for u in realm["users"]:
            uuid.UUID(u["id"])
            self.assertNotIn(u["id"], kc_ids)
            kc_ids.add(u["id"])
            uname = u["username"].lower()
            self.assertNotIn(uname, kc_usernames)
            kc_usernames.add(uname)
            creds = u.get("credentials", [])
            self.assertTrue(any(c.get("type") == "password" and c.get("value") == "1234" for c in creds))
            attrs = u.get("attributes", {})
            tids = attrs.get("tenant_id", [])
            if tids and tids[0] != "platform":
                counts[tids[0]] = counts.get(tids[0], 0) + 1
                self.assertEqual(attrs.get("company_id"), tids)

        for tid in ("societe-ee", "telecom-a", "restaurant-b"):
            self.assertEqual(counts.get(tid, 0), 10, f"Keycloak realm doit contenir 10 utilisateurs pour {tid}")

    def test_demo_portal_is_strictly_login_gated_without_demo_token_dump(self) -> None:
        code, html = self._req("GET", "/demo")
        self.assertEqual(code, 200)
        body = str(html)
        self.assertIn("/api/v1/auth/login", body)
        self.assertIn('id="auth-screen"', body)
        self.assertIn('id="login-identifier"', body)
        self.assertIn('id="login-password"', body)
        self.assertIn('id="btn-logout"', body)
        self.assertNotIn("/api/v1/demo/tokens", body)


if __name__ == "__main__":
    unittest.main()
