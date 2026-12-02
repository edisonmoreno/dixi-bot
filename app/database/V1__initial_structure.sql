-- =====================================================
-- EXTENSIONES
-- =====================================================
CREATE EXTENSION IF NOT EXISTS vector;
-- habilita gen_random_uuid()
CREATE EXTENSION IF NOT EXISTS pgcrypto;
-- =====================================================
-- FUNCIÓN PARA updated_at
-- =====================================================
CREATE OR REPLACE FUNCTION set_updated_at() RETURNS TRIGGER AS $$ BEGIN NEW.updated_at = NOW();
RETURN NEW;
END;
$$ LANGUAGE plpgsql;
-- =====================================================
-- TENANTS (empresas registradas)
-- =====================================================
CREATE TABLE tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'SUSPENDED', 'INACTIVE')),
    plan VARCHAR(50) DEFAULT 'FREE',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER trg_tenants_updated BEFORE
UPDATE ON tenants FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
CREATE TABLE tenant_settings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    timezone VARCHAR(50) NOT NULL DEFAULT 'America/Bogota',
    business_hours JSONB DEFAULT '{}'::jsonb,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER trg_tenant_settings_updated BEFORE
UPDATE ON tenant_settings FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
CREATE TABLE agents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    name VARCHAR(100) NOT NULL,
    description TEXT,
    instructions TEXT NOT NULL DEFAULT 'Eres un asistente profesional.',
    tone VARCHAR(30) DEFAULT 'Profesional',
    language VARCHAR(10) DEFAULT 'es',
    temperature NUMERIC(2, 1) NOT NULL DEFAULT 0.5 CHECK (
        temperature BETWEEN 0.0 AND 1.0
    ),
    -- Tokens de Salida
    max_tokens INTEGER NOT NULL DEFAULT 300 CHECK (
        max_tokens BETWEEN 1 AND 4000
    ),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER trg_agents_updated BEFORE
UPDATE ON agents FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
-- PLANES (catálogo)
-- =====================================================
CREATE TABLE plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(100) NOT NULL UNIQUE,
    -- 'Beta tester', 'Believers', 'Basic', 'Pro', 'Enterprise'
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'INACTIVE')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE TRIGGER trg_plans_updated BEFORE
UPDATE ON plans FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
INSERT INTO plans (name)
VALUES ('Beta tester'),
    ('Believers'),
    ('Basic'),
    ('Pro'),
    ('Enterprise');
-- =====================================================
CREATE TABLE subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    plan_id UUID NOT NULL REFERENCES plans(id),
    status VARCHAR(20) NOT NULL CHECK (
        status IN (
            'ACTIVE',
            'CANCELED',
            'EXPIRED'
        )
    ),
    period_start TIMESTAMPTZ NOT NULL,
    period_end TIMESTAMPTZ,
    -- NULL = sin vencimiento
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_subscriptions_period CHECK (
        period_end IS NULL
        OR period_end >= period_start
    )
);
CREATE TRIGGER trg_subscriptions_updated BEFORE
UPDATE ON subscriptions FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- Una sola suscripción vigente por tenant
CREATE UNIQUE INDEX uq_subscriptions_one_live_per_tenant ON subscriptions (tenant_id)
WHERE status IN ('TRIALING', 'ACTIVE', 'PAST_DUE');
CREATE INDEX idx_subscriptions_tenant ON subscriptions (tenant_id);
-- 
-- 
-- 
-- settings JSONB NOT NULL DEFAULT '{
--     "provider": "openai",
--     "model": "gemini-3.5-flash-lite",
--     "temperature": 0.5,
--     "timeout": 30,
--     "max_tokens": 300,
--     "max_retries": 2
-- }',
-- 
-- 
--;
-- =====================================================
-- SEGURIDAD
-- =====================================================
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) NOT NULL,
    full_name VARCHAR(150) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE' CHECK (status IN ('ACTIVE', 'INACTIVE')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE UNIQUE INDEX uq_users_external_id ON users (external_id);
CREATE UNIQUE INDEX uq_users_email ON users (lower(email));
CREATE TRIGGER trg_users_updated BEFORE
UPDATE ON users FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
CREATE TABLE tenant_users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    user_id UUID NOT NULL REFERENCES users(id),
    role VARCHAR(20) NOT NULL DEFAULT 'AGENT' CHECK (role IN ('OWNER', 'ADMIN', 'AGENT')),
    availability VARCHAR(20) NOT NULL DEFAULT 'OFFLINE' CHECK (
        availability IN ('ONLINE', 'BUSY', 'AWAY', 'OFFLINE')
    ),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_tenant_users_tenant_user UNIQUE (tenant_id, user_id)
);
CREATE INDEX idx_tenant_users_user ON tenant_users(user_id);
CREATE TRIGGER trg_tenant_users_updated BEFORE
UPDATE ON tenant_users FOR EACH ROW EXECUTE FUNCTION set_updated_at();
-- =====================================================
CREATE TABLE tenant_invitations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES tenants(id),
    email VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'AGENT' CHECK (role IN ('ADMIN', 'AGENT')),
    -- Token aleatorio seguro enviado al email por el backend
    token VARCHAR(64) NOT NULL,
    invited_by_user_id UUID NOT NULL REFERENCES users(id),
    status VARCHAR(20) NOT NULL DEFAULT 'PENDING' CHECK (
        status IN (
            'PENDING',
            'ACCEPTED',
            'EXPIRED',
            'REVOKED',
            'REJECTED'
        )
    ),
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_invitation_token UNIQUE (token),
    CONSTRAINT fk_invitations_tenant_user FOREIGN KEY (tenant_id, invited_by_user_id) REFERENCES users(tenant_id, id)
);
CREATE INDEX idx_invitations_email_tenant ON tenant_invitations (lower(email), tenant_id);
CREATE INDEX idx_invitations_token ON tenant_invitations (token);
CREATE INDEX idx_invitations_tenant_invited_by_user_id ON conversations(tenant_id, invited_by_user_id);
CREATE TRIGGER trg_tenant_invitations_updated BEFORE
UPDATE ON tenant_invitations FOR EACH ROW EXECUTE FUNCTION set_updated_at();