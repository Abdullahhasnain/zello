"""Seed the isolated public client demo storefront.

Revision ID: 0004
Revises: 0003
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    op.execute("""
        INSERT INTO tenants (id, name, slug, status, phase, branding)
        VALUES ('a73b196b-4c1e-48d8-8c34-3eaf6a11c001', 'Zello Voice Demo',
                'zello-voice-demo', 'pilot', 'phase_2',
                '{"greetingPersona":"Zello","selected_plan":"growth"}'::jsonb)
        ON CONFLICT (slug) DO NOTHING
    """)
    op.execute("""
        INSERT INTO tenant_feature_flags (id, tenant_id, key, enabled)
        SELECT 'a73b196b-4c1e-48d8-8c34-3eaf6a11c002', id, 'voice_enabled', true
        FROM tenants WHERE slug = 'zello-voice-demo'
        ON CONFLICT (tenant_id, key) DO NOTHING
    """)
    op.execute("""
        INSERT INTO categories (id, tenant_id, name, slug)
        SELECT 'a73b196b-4c1e-48d8-8c34-3eaf6a11c003', id,
               'Demo Clothing', 'demo-clothing'
        FROM tenants WHERE slug = 'zello-voice-demo'
        ON CONFLICT (tenant_id, slug) DO NOTHING
    """)
    op.execute("""
        INSERT INTO products (id, tenant_id, external_id, title, description,
                              price, currency, stock_qty, category_id, images,
                              attributes, status)
        SELECT item.id::uuid, tenant.id, item.external_id, item.title,
               item.description, item.price, 'PKR', item.stock_qty,
               category.id, '[]'::jsonb, item.attributes::jsonb, item.status
        FROM tenants AS tenant
        JOIN categories AS category ON category.tenant_id = tenant.id
                                   AND category.slug = 'demo-clothing'
        CROSS JOIN (VALUES
          ('a73b196b-4c1e-48d8-8c34-3eaf6a11c010', 'DEMO-KURTA',
           'DEMO Blue Kurta', 'Demo cotton kurta for testing only.',
           2500, 8, '{"color":"blue","fabric":"cotton"}', 'active'),
          ('a73b196b-4c1e-48d8-8c34-3eaf6a11c011', 'DEMO-SHIRT',
           'DEMO White Shirt', 'Demo shirt for testing only.',
           1800, 5, '{"color":"white"}', 'active'),
          ('a73b196b-4c1e-48d8-8c34-3eaf6a11c012', 'DEMO-JACKET',
           'DEMO Black Jacket', 'Out of stock demo item for testing only.',
           4200, 0, '{"color":"black"}', 'out_of_stock')
        ) AS item(id, external_id, title, description, price, stock_qty,
                  attributes, status)
        WHERE tenant.slug = 'zello-voice-demo'
        ON CONFLICT (tenant_id, external_id) DO NOTHING
    """)


def downgrade() -> None:
    # Keep any client test orders and conversations if the schema is rolled back.
    pass
