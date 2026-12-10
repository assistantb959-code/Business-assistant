-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";

-- 1. TENANTS (BUSINESSES)
CREATE TABLE businesses (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name            TEXT NOT NULL,
    slug            TEXT NOT NULL UNIQUE,                 -- used in ?business=zuri
    ai_name         TEXT GENERATED ALWAYS AS (name || ' Assistant') STORED,
    owner_name      TEXT NOT NULL,
    owner_phone     TEXT NOT NULL UNIQUE,                 -- used for SUB- payment matching
    whatsapp_number TEXT,
    instagram_handle TEXT,
    website_url     TEXT,
    location        TEXT,
    category        TEXT,
    plan            TEXT NOT NULL CHECK (plan IN ('starter','basic','pro','premium')),
    plan_price_rwf  INTEGER NOT NULL,
    status          TEXT NOT NULL DEFAULT 'active'
                    CHECK (status IN ('active','grace_3d','grace_7d','paused','deleted')),
    next_due_at     TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_businesses_status ON businesses(status);
CREATE INDEX idx_businesses_phone  ON businesses(owner_phone);

-- 2. USERS (CEO, Salesman, Manager, etc.)
CREATE TABLE users (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email        TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    full_name    TEXT NOT NULL,
    role         TEXT NOT NULL CHECK (role IN ('ceo','sales','support','finance','manager')),
    business_id  UUID REFERENCES businesses(id) ON DELETE CASCADE,  -- NULL for T-BAG staff
    is_active    BOOLEAN NOT NULL DEFAULT TRUE,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_users_business ON users(business_id);

-- 3. PRODUCTS
CREATE TABLE products (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id  UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    name         TEXT NOT NULL,
    description  TEXT,
    price_rwf    INTEGER NOT NULL CHECK (price_rwf >= 0),
    image_url    TEXT,
    stock        INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
    embedding    vector(768),                             -- For AI Search
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX idx_products_business ON products(business_id);

-- 4. SALES (Flow 1: Customer -> Business)
CREATE TABLE sales (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    customer_phone  TEXT,
    total_rwf       INTEGER NOT NULL CHECK (total_rwf >= 0),
    reference       TEXT NOT NULL UNIQUE CHECK (reference LIKE 'SALE-%'),
    status          TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','paid','refunded')),
    channel         TEXT NOT NULL CHECK (channel IN ('widget','whatsapp','instagram','manual')),
    paid_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. SUBSCRIPTION PAYMENTS (Flow 2: Business -> T-BAG)
CREATE TABLE subscription_payments (
    id              UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    business_id     UUID NOT NULL REFERENCES businesses(id) ON DELETE CASCADE,
    amount_rwf      INTEGER NOT NULL CHECK (amount_rwf > 0),
    method          TEXT NOT NULL CHECK (method IN ('mtn_momo','airtel','bk','equity','visa','stripe','paypal')),
    reference       TEXT NOT NULL UNIQUE CHECK (reference LIKE 'SUB-%'),
    txn_id          TEXT,
    status          TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','paid','partial','failed')),
    raw_source      JSONB,
    paid_at         TIMESTAMPTZ,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 6. PAYMENT GUARD (SMS INBOX)
CREATE TABLE sms_inbox (
    id           UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    txn_id       TEXT NOT NULL UNIQUE,                    -- Prevents duplicate processing
    raw_body     TEXT NOT NULL,
    source       TEXT NOT NULL CHECK (source IN ('mtn','airtel','bk','equity','stripe','paypal','other')),
    parsed_amount   INTEGER,
    parsed_phone    TEXT,
    parsed_name     TEXT,
    parsed_ref_code TEXT,
    matched_business_id UUID REFERENCES businesses(id),
    match_status TEXT NOT NULL DEFAULT 'pending' CHECK (match_status IN ('pending','matched_sub','matched_sale','unmatched','flagged')),
    received_at  TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    processed_at TIMESTAMPTZ
);

-- Enable Row Level Security (Tenant Isolation)
ALTER TABLE products ENABLE ROW LEVEL SECURITY;
ALTER TABLE sales ENABLE ROW LEVEL SECURITY;
ALTER TABLE subscription_payments ENABLE ROW LEVEL SECURITY;

CREATE POLICY tenant_iso_products ON products USING (business_id = current_setting('app.tenant_id', TRUE)::uuid);
CREATE POLICY tenant_iso_sales ON sales USING (business_id = current_setting('app.tenant_id', TRUE)::uuid);
CREATE POLICY tenant_iso_subpay ON subscription_payments USING (business_id = current_setting('app.tenant_id', TRUE)::uuid);
