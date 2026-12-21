-- =============================================================================
-- CLIA Mini-SaaS : Schema PostgreSQL 16 Multi-Tenant avec Row-Level Security
-- Ticket Jira : CLIA-10 (Keycloak OIDC + PostgreSQL 16 RLS)
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Role applicatif non-superuser soumis strictement aux politiques RLS
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'clia_app') THEN
        CREATE ROLE clia_app LOGIN PASSWORD 'change_me_local_dev';
    END IF;
END
$$;

-- -----------------------------------------------------------------------------
-- 1. Table des locataires (Plan de controle)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS tenants (
    id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug               VARCHAR(64) NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9-]+$'),
    cost_center        VARCHAR(64) NOT NULL,
    monthly_budget_usd NUMERIC(10, 2) NOT NULL DEFAULT 120.00 CHECK (monthly_budget_usd > 0),
    cpu_quota          VARCHAR(16) NOT NULL DEFAULT '1000m',
    ram_quota          VARCHAR(16) NOT NULL DEFAULT '1Gi',
    created_at         TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- -----------------------------------------------------------------------------
-- 1bis. Table des utilisateurs cloisonnes par entreprise (10 utilisateurs / tenant)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    company_id    VARCHAR(64) NOT NULL,
    tenant_slug   VARCHAR(64) NOT NULL,
    login         VARCHAR(160) NOT NULL UNIQUE CHECK (login ~ '^[a-z0-9._-]+@[a-z0-9.-]+\.[a-z]{2,}$'),
    password_hash TEXT NOT NULL,
    display_name  VARCHAR(128) NOT NULL,
    title         VARCHAR(128) NOT NULL,
    roles         TEXT[] NOT NULL DEFAULT ARRAY['tenant_user']::TEXT[],
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (company_id = tenant_slug),
    UNIQUE (tenant_id, login)
);

CREATE INDEX IF NOT EXISTS idx_users_tenant_slug ON users (tenant_slug);
CREATE INDEX IF NOT EXISTS idx_users_company_id  ON users (company_id);

-- -----------------------------------------------------------------------------
-- 2. Documents stockes sur MinIO S3 et enrichis par le pipeline DL/DLP
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS documents (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id         UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    tenant_slug       VARCHAR(64) NOT NULL,
    bucket_name       VARCHAR(128) NOT NULL,
    object_key        TEXT NOT NULL,
    mime_type         VARCHAR(128) NOT NULL,
    size_bytes        BIGINT NOT NULL CHECK (size_bytes >= 0),
    storage_tier      VARCHAR(16) NOT NULL DEFAULT 'hot' CHECK (storage_tier IN ('hot', 'warm', 'cold', 'quarantine')),
    domain_label      VARCHAR(32),
    sensitivity_level VARCHAR(8) CHECK (sensitivity_level IN ('C0', 'C1', 'C2', 'C3')),
    confidence_score  REAL CHECK (confidence_score >= 0.0 AND confidence_score <= 1.0),
    pii_detected      BOOLEAN NOT NULL DEFAULT FALSE,
    quarantined       BOOLEAN NOT NULL DEFAULT FALSE,
    dl_classified     BOOLEAN NOT NULL DEFAULT FALSE,
    updated_at        TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, bucket_name, object_key)
);

CREATE INDEX IF NOT EXISTS idx_documents_tenant_slug ON documents (tenant_slug);
CREATE INDEX IF NOT EXISTS idx_documents_tier ON documents (tenant_slug, storage_tier);

-- -----------------------------------------------------------------------------
-- 3. File de revue Human-in-the-Loop (HITL) et conformite RGPD / Loi 09-08
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS hitl_reviews (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id  UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    tenant_id    UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    tenant_slug  VARCHAR(64) NOT NULL,
    reason       TEXT NOT NULL,
    status       VARCHAR(24) NOT NULL DEFAULT 'PENDING' CHECK (status IN ('PENDING', 'APPROVED', 'QUARANTINED', 'REJECTED')),
    reviewer_sub VARCHAR(128),
    final_label  VARCHAR(32),
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    resolved_at  TIMESTAMPTZ
);

-- -----------------------------------------------------------------------------
-- 4. Journal des acces S3 (source features RFM pour le ML Tiering S3)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS s3_access_events (
    id             BIGSERIAL PRIMARY KEY,
    document_id    UUID NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    tenant_id      UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    tenant_slug    VARCHAR(64) NOT NULL,
    action_type    VARCHAR(16) NOT NULL CHECK (action_type IN ('PUT', 'GET', 'HEAD', 'DL_SCAN', 'DELETE')),
    source_channel VARCHAR(32) NOT NULL DEFAULT 'minio-s3',
    occurred_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_s3_access_rfm ON s3_access_events (tenant_slug, document_id, occurred_at DESC);

-- -----------------------------------------------------------------------------
-- 5. Previsions FinOps J+30 et economies ILM par locataire
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS finops_forecasts (
    id                       UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id                UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    tenant_slug              VARCHAR(64) NOT NULL,
    forecast_date            DATE NOT NULL,
    predicted_cost_usd       NUMERIC(10, 4) NOT NULL,
    lower_bound_p05          NUMERIC(10, 4) NOT NULL,
    upper_bound_p95          NUMERIC(10, 4) NOT NULL,
    idle_waste_usd           NUMERIC(10, 4) NOT NULL DEFAULT 0,
    projected_ilm_saving_usd NUMERIC(10, 4) NOT NULL DEFAULT 0,
    created_at               TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (tenant_id, forecast_date)
);

-- -----------------------------------------------------------------------------
-- 6. Coffre PDF securise (stockage isole /storage/{company_id}/{user_id}/{id}.pdf)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pdf_documents (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    company_id      VARCHAR(64) NOT NULL,
    tenant_slug     VARCHAR(64) NOT NULL,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    filename        VARCHAR(255) NOT NULL,
    mime_type       VARCHAR(64) NOT NULL DEFAULT 'application/pdf' CHECK (mime_type = 'application/pdf'),
    size_bytes      BIGINT NOT NULL CHECK (size_bytes > 0 AND size_bytes <= 5242880),
    sha256_checksum CHAR(64) NOT NULL,
    storage_path    TEXT NOT NULL UNIQUE,
    pdf_version     VARCHAR(16),
    page_count      INT NOT NULL DEFAULT 1 CHECK (page_count >= 1),
    uploaded_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (company_id = tenant_slug)
);

CREATE INDEX IF NOT EXISTS idx_pdf_docs_company_user ON pdf_documents (company_id, user_id);

-- -----------------------------------------------------------------------------
-- 7. Rapports de tests/analyses PDF lies au triplet (document_id, user_id, company_id)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS pdf_test_reports (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    document_id     UUID NOT NULL REFERENCES pdf_documents(id) ON DELETE CASCADE,
    owner_user_id   UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    user_id         UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    company_id      VARCHAR(64) NOT NULL,
    tenant_slug     VARCHAR(64) NOT NULL,
    requested_tests TEXT[] NOT NULL,
    overall_status  VARCHAR(16) NOT NULL CHECK (overall_status IN ('PASS', 'WARN', 'FAIL')),
    report_sha256   CHAR(64) NOT NULL,
    storage_path    TEXT NOT NULL UNIQUE,
    report_payload  JSONB NOT NULL,
    executed_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CHECK (company_id = tenant_slug)
);

CREATE INDEX IF NOT EXISTS idx_pdf_reports_triplet ON pdf_test_reports (company_id, document_id, user_id);

-- =============================================================================
-- ACTIVATION ROW-LEVEL SECURITY (RLS) STRICTE PAR LOCATAIRE
-- Chaque requete applicative doit executer :
--   SET LOCAL app.current_tenant = '<tenant_slug_from_verified_jwt>';
-- =============================================================================

ALTER TABLE users             ENABLE ROW LEVEL SECURITY;
ALTER TABLE users             FORCE  ROW LEVEL SECURITY;
ALTER TABLE documents         ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents         FORCE  ROW LEVEL SECURITY;
ALTER TABLE hitl_reviews      ENABLE ROW LEVEL SECURITY;
ALTER TABLE hitl_reviews      FORCE  ROW LEVEL SECURITY;
ALTER TABLE s3_access_events  ENABLE ROW LEVEL SECURITY;
ALTER TABLE s3_access_events  FORCE  ROW LEVEL SECURITY;
ALTER TABLE finops_forecasts  ENABLE ROW LEVEL SECURITY;
ALTER TABLE finops_forecasts  FORCE  ROW LEVEL SECURITY;
ALTER TABLE pdf_documents     ENABLE ROW LEVEL SECURITY;
ALTER TABLE pdf_documents     FORCE  ROW LEVEL SECURITY;
ALTER TABLE pdf_test_reports  ENABLE ROW LEVEL SECURITY;
ALTER TABLE pdf_test_reports  FORCE  ROW LEVEL SECURITY;

DROP POLICY IF EXISTS tenant_isolation_users ON users;
CREATE POLICY tenant_isolation_users ON users
    USING (tenant_slug = current_setting('app.current_tenant', true)
       AND company_id  = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true)
       AND company_id  = current_setting('app.current_tenant', true));

DROP POLICY IF EXISTS tenant_isolation_documents ON documents;
CREATE POLICY tenant_isolation_documents ON documents
    USING (tenant_slug = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true));

DROP POLICY IF EXISTS tenant_isolation_hitl ON hitl_reviews;
CREATE POLICY tenant_isolation_hitl ON hitl_reviews
    USING (tenant_slug = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true));

DROP POLICY IF EXISTS tenant_isolation_s3_events ON s3_access_events;
CREATE POLICY tenant_isolation_s3_events ON s3_access_events
    USING (tenant_slug = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true));

DROP POLICY IF EXISTS tenant_isolation_forecasts ON finops_forecasts;
CREATE POLICY tenant_isolation_forecasts ON finops_forecasts
    USING (tenant_slug = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true));

-- Option 1 RLS : imperméabilité inter-entreprises + propriétaire OU superviseur (compliance_officer/finops_admin)
DROP POLICY IF EXISTS tenant_isolation_pdf_documents ON pdf_documents;
CREATE POLICY tenant_isolation_pdf_documents ON pdf_documents
    USING (
        company_id = current_setting('app.current_tenant', true)
        AND (
            user_id::TEXT = current_setting('app.current_user_id', true)
            OR current_setting('app.current_roles', true) ~ '(compliance_officer|finops_admin)'
        )
    )
    WITH CHECK (
        company_id = current_setting('app.current_tenant', true)
        AND user_id::TEXT = current_setting('app.current_user_id', true)
    );

DROP POLICY IF EXISTS tenant_isolation_pdf_test_reports ON pdf_test_reports;
CREATE POLICY tenant_isolation_pdf_test_reports ON pdf_test_reports
    USING (
        company_id = current_setting('app.current_tenant', true)
        AND (
            owner_user_id::TEXT = current_setting('app.current_user_id', true)
            OR user_id::TEXT = current_setting('app.current_user_id', true)
            OR current_setting('app.current_roles', true) ~ '(compliance_officer|finops_admin)'
        )
    )
    WITH CHECK (
        company_id = current_setting('app.current_tenant', true)
        AND user_id::TEXT = current_setting('app.current_user_id', true)
    );

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO clia_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO clia_app;

-- =============================================================================
-- DONNEES INITIALES MULTI-LOCATAIRES : SOCIETE E&E, TELECOM A & RESTAURANT B
-- =============================================================================
INSERT INTO tenants (slug, cost_center, monthly_budget_usd, cpu_quota, ram_quota)
VALUES
    ('societe-ee',   'cc-ee-01',    16.00, '1000m',  '1Gi'),
    ('telecom-a',    'cc-tel-01',   22.00, '1500m',  '1536Mi'),
    ('restaurant-b', 'cc-resto-01', 14.00, '1000m',  '1Gi')
ON CONFLICT (slug) DO NOTHING;

-- =============================================================================
-- UTILISATEURS INITIAUX (10 PAR ENTREPRISE, UUID UNIQUES, MOT DE PASSE 1234)
-- =============================================================================
-- 10 utilisateurs isoles pour societe-ee
INSERT INTO users (id, tenant_id, company_id, tenant_slug, login, password_hash, display_name, title, roles)
SELECT v.id, t.id, t.slug, t.slug, v.login, crypt('1234', gen_salt('bf')), v.display_name, v.title, v.roles
FROM tenants t
JOIN (VALUES
    ('a19ae9ca-ea29-5cac-8bba-b684b256d7b7'::UUID, 'societe-ee', 'sanae.benali@societe-ee.ma', 'Sanae Benali', 'Comptable', ARRAY['tenant_user']::TEXT[]),
    ('17828e17-00a2-5b8e-ad1a-45636a543f80'::UUID, 'societe-ee', 'karim.tazi@societe-ee.ma', 'Karim Tazi', 'DAF & Conformité', ARRAY['tenant_user', 'finops_admin', 'compliance_officer']::TEXT[]),
    ('6ff5173b-9712-58bf-a981-7703db1d4bd8'::UUID, 'societe-ee', 'mehdi.alaoui@societe-ee.ma', 'Mehdi Alaoui', 'Contrôleur de Gestion', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('f9fcfbbc-6470-5089-8878-f972634d869c'::UUID, 'societe-ee', 'salma.elidrissi@societe-ee.ma', 'Salma El Idrissi', 'Auditrice Interne', ARRAY['tenant_user', 'compliance_officer']::TEXT[]),
    ('cc8c3894-dee5-51f0-a1db-ccc64461c2af'::UUID, 'societe-ee', 'rachid.bennani@societe-ee.ma', 'Rachid Bennani', 'Responsable Achats', ARRAY['tenant_user']::TEXT[]),
    ('cc6bfde9-a839-50af-9fff-d4c07792cfa7'::UUID, 'societe-ee', 'imane.chraibi@societe-ee.ma', 'Imane Chraibi', 'Comptable Fournisseurs', ARRAY['tenant_user']::TEXT[]),
    ('43a63894-b92c-597c-acb9-11b32794a88d'::UUID, 'societe-ee', 'tarik.fassi@societe-ee.ma', 'Tarik Fassi', 'Trésorier', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('3b1a63d5-962d-5369-a7d2-adb9ec84e784'::UUID, 'societe-ee', 'houda.berrada@societe-ee.ma', 'Houda Berrada', 'Juriste RGPD', ARRAY['tenant_user', 'compliance_officer']::TEXT[]),
    ('52cc5e40-06ff-581d-b64d-d319d22a8d89'::UUID, 'societe-ee', 'amine.kettani@societe-ee.ma', 'Amine Kettani', 'Ingénieur Facturation', ARRAY['tenant_user']::TEXT[]),
    ('40a56d26-3a80-5539-ae71-5d023320fa93'::UUID, 'societe-ee', 'laila.mansouri@societe-ee.ma', 'Laila Mansouri', 'Assistante Comptable', ARRAY['tenant_user']::TEXT[])
) AS v(id, slug, login, display_name, title, roles) ON v.slug = t.slug
ON CONFLICT (login) DO NOTHING;

-- 10 utilisateurs isoles pour telecom-a
INSERT INTO users (id, tenant_id, company_id, tenant_slug, login, password_hash, display_name, title, roles)
SELECT v.id, t.id, t.slug, t.slug, v.login, crypt('1234', gen_salt('bf')), v.display_name, v.title, v.roles
FROM tenants t
JOIN (VALUES
    ('c39993c0-3c93-5aac-a102-2a0f353aa0bf'::UUID, 'telecom-a', 'youssef.amrani@telecom-a.ma', 'Youssef Amrani', 'Chargé Facturation', ARRAY['tenant_user']::TEXT[]),
    ('8dc90983-ef5e-5fbf-9474-c400b9d4a16a'::UUID, 'telecom-a', 'nadia.idrissi@telecom-a.ma', 'Nadia Idrissi', 'DPO & FinOps Lead', ARRAY['tenant_user', 'compliance_officer', 'finops_admin']::TEXT[]),
    ('d3d0fd94-5036-5b79-9212-25fea10bb1b7'::UUID, 'telecom-a', 'hamza.lahlou@telecom-a.ma', 'Hamza Lahlou', 'Analyste FinOps Cloud', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('1b2a2e25-cc76-5860-8bcb-a031196569da'::UUID, 'telecom-a', 'khadija.sqalli@telecom-a.ma', 'Khadija Sqalli', 'Responsable Conformité 09-08', ARRAY['tenant_user', 'compliance_officer']::TEXT[]),
    ('b22bd466-0b05-536b-8d86-dcd61cb8437b'::UUID, 'telecom-a', 'othmane.bennis@telecom-a.ma', 'Othmane Bennis', 'Facturation B2B Fibre', ARRAY['tenant_user']::TEXT[]),
    ('185717c2-d1bd-5552-baef-78e092d4e2ce'::UUID, 'telecom-a', 'zainab.tahar@telecom-a.ma', 'Zainab Tahar', 'Recouvrement Clients', ARRAY['tenant_user']::TEXT[]),
    ('f4f4dec3-7d97-5441-b4ba-f1be75c6b3bf'::UUID, 'telecom-a', 'adnane.elalami@telecom-a.ma', 'Adnane El Alami', 'Contrôleur Revenus', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('f8cd8d91-cef4-5f05-a320-d782c36832f9'::UUID, 'telecom-a', 'meriem.ouazzani@telecom-a.ma', 'Meriem Ouazzani', 'Auditrice DLP & HITL', ARRAY['tenant_user', 'compliance_officer']::TEXT[]),
    ('eb05118c-ec5d-5df6-9111-f5afe5b24d9e'::UUID, 'telecom-a', 'soufiane.raji@telecom-a.ma', 'Soufiane Raji', 'Gestionnaire Contrats 5G', ARRAY['tenant_user']::TEXT[]),
    ('a68482bc-76fe-5829-8b3a-e1217ef2c124'::UUID, 'telecom-a', 'fatima.zouhair@telecom-a.ma', 'Fatima Zouhair', 'Assistante Facturation', ARRAY['tenant_user']::TEXT[])
) AS v(id, slug, login, display_name, title, roles) ON v.slug = t.slug
ON CONFLICT (login) DO NOTHING;

-- 10 utilisateurs isoles pour restaurant-b
INSERT INTO users (id, tenant_id, company_id, tenant_slug, login, password_hash, display_name, title, roles)
SELECT v.id, t.id, t.slug, t.slug, v.login, crypt('1234', gen_salt('bf')), v.display_name, v.title, v.roles
FROM tenants t
JOIN (VALUES
    ('3141af35-da47-5361-9917-9c4a8249a6b5'::UUID, 'restaurant-b', 'omar.chraibi@restaurant-b.ma', 'Omar Chraibi', 'Responsable Caisse', ARRAY['tenant_user']::TEXT[]),
    ('76fff7c5-dc2e-56b5-b35a-f5ebc949c23a'::UUID, 'restaurant-b', 'salma.berrada@restaurant-b.ma', 'Salma Berrada', 'Gérante & Compta', ARRAY['tenant_user', 'compliance_officer', 'finops_admin']::TEXT[]),
    ('7c474149-237a-5aa3-8f0c-2185baac6ad8'::UUID, 'restaurant-b', 'yassine.malki@restaurant-b.ma', 'Yassine Malki', 'Contrôleur Coûts F&B', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('d5abeb21-fc9b-54d9-a151-1f5f7d106f3d'::UUID, 'restaurant-b', 'ghita.naciri@restaurant-b.ma', 'Ghita Naciri', 'Référente RGPD & Paie', ARRAY['tenant_user', 'compliance_officer']::TEXT[]),
    ('5b644755-6c49-5eb8-a674-ac216c3cab0f'::UUID, 'restaurant-b', 'bilal.kabbaj@restaurant-b.ma', 'Bilal Kabbaj', 'Économe & Achats', ARRAY['tenant_user']::TEXT[]),
    ('f8b09e27-9eb9-5d9a-98ff-a31e6e880c4d'::UUID, 'restaurant-b', 'sara.filali@restaurant-b.ma', 'Sara Filali', 'Caissière Soir', ARRAY['tenant_user']::TEXT[]),
    ('f349c5e2-f78a-54ae-968f-dd200ba4319b'::UUID, 'restaurant-b', 'nabil.hassani@restaurant-b.ma', 'Nabil Hassani', 'Assistant de Direction', ARRAY['tenant_user', 'finops_admin']::TEXT[]),
    ('ec2b9e5f-6e9d-5a97-b4d4-cd0a8db1277f'::UUID, 'restaurant-b', 'asmae.sabraoui@restaurant-b.ma', 'Asmae Sabraoui', 'Comptable Fournisseurs', ARRAY['tenant_user']::TEXT[]),
    ('dc6dd152-4c03-53c6-bc8d-00efa3568cca'::UUID, 'restaurant-b', 'driss.elmrini@restaurant-b.ma', 'Driss El Mrini', 'Superviseur Salle & Z', ARRAY['tenant_user']::TEXT[]),
    ('2422ee76-2639-56ad-893e-442bf146ecd8'::UUID, 'restaurant-b', 'chaimae.bouzidi@restaurant-b.ma', 'Chaimae Bouzidi', 'Gestionnaire Stocks', ARRAY['tenant_user']::TEXT[])
) AS v(id, slug, login, display_name, title, roles) ON v.slug = t.slug
ON CONFLICT (login) DO NOTHING;
