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
-- 2. Documents stockes sur MinIO S3 et enrichis par le pipeline DL/DLP/RAG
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
    rag_indexed       BOOLEAN NOT NULL DEFAULT FALSE,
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
    action_type    VARCHAR(16) NOT NULL CHECK (action_type IN ('PUT', 'GET', 'HEAD', 'RAG_HIT', 'DELETE')),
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
-- 6. Tracabilite des executions agentiques LangGraph + MCP & Approbations HITL
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS agent_executions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id       UUID NOT NULL REFERENCES tenants(id) ON DELETE CASCADE,
    tenant_slug     VARCHAR(64) NOT NULL,
    agent_name      VARCHAR(32) NOT NULL CHECK (agent_name IN ('doc-agent', 'dlp-agent', 'finops-agent')),
    actor_sub       VARCHAR(128) NOT NULL,
    action_risk     VARCHAR(16) NOT NULL CHECK (action_risk IN ('READ_ONLY', 'MUTATION_HITL')),
    approval_status VARCHAR(24) NOT NULL DEFAULT 'AUTO_EXECUTED'
                    CHECK (approval_status IN ('AUTO_EXECUTED', 'PENDING_APPROVAL', 'APPROVED', 'REJECTED', 'BLOCKED')),
    jira_issue_key  VARCHAR(32),
    total_tokens    INTEGER NOT NULL DEFAULT 0,
    latency_ms      INTEGER NOT NULL DEFAULT 0,
    audit_payload   JSONB NOT NULL DEFAULT '{}'::jsonb,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- =============================================================================
-- ACTIVATION ROW-LEVEL SECURITY (RLS) STRICTE PAR LOCATAIRE
-- Chaque requete applicative doit executer :
--   SET LOCAL app.current_tenant = '<tenant_slug_from_verified_jwt>';
-- =============================================================================

ALTER TABLE documents         ENABLE ROW LEVEL SECURITY;
ALTER TABLE documents         FORCE  ROW LEVEL SECURITY;
ALTER TABLE hitl_reviews      ENABLE ROW LEVEL SECURITY;
ALTER TABLE hitl_reviews      FORCE  ROW LEVEL SECURITY;
ALTER TABLE s3_access_events  ENABLE ROW LEVEL SECURITY;
ALTER TABLE s3_access_events  FORCE  ROW LEVEL SECURITY;
ALTER TABLE finops_forecasts  ENABLE ROW LEVEL SECURITY;
ALTER TABLE finops_forecasts  FORCE  ROW LEVEL SECURITY;
ALTER TABLE agent_executions  ENABLE ROW LEVEL SECURITY;
ALTER TABLE agent_executions  FORCE  ROW LEVEL SECURITY;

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

DROP POLICY IF EXISTS tenant_isolation_agents ON agent_executions;
CREATE POLICY tenant_isolation_agents ON agent_executions
    USING (tenant_slug = current_setting('app.current_tenant', true))
    WITH CHECK (tenant_slug = current_setting('app.current_tenant', true));

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO clia_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO clia_app;

-- =============================================================================
-- DONNEES INITIALES SPRINT 1 : LOCATAIRES FINANCE & TECH
-- =============================================================================
INSERT INTO tenants (slug, cost_center, monthly_budget_usd, cpu_quota, ram_quota)
VALUES
    ('finance', 'cc-fin-01', 120.00, '1000m', '1Gi'),
    ('tech',    'cc-tech-01', 150.00, '1000m', '1Gi')
ON CONFLICT (slug) DO NOTHING;
