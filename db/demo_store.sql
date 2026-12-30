-- Local demo only. All IDs are fixed so this seed can be safely rerun.
BEGIN;
INSERT INTO tenants (id, name, slug, status, phase, branding)
VALUES ('a73b196b-4c1e-48d8-8c34-3eaf6a11c001', 'Zello Voice Demo',
        'zello-voice-demo', 'pilot', 'phase_2',
        '{"greetingPersona":"Zello","selected_plan":"growth"}'::jsonb)
ON CONFLICT (slug) DO NOTHING;

INSERT INTO tenant_feature_flags (id, tenant_id, key, enabled)
VALUES ('a73b196b-4c1e-48d8-8c34-3eaf6a11c002',
        'a73b196b-4c1e-48d8-8c34-3eaf6a11c001', 'voice_enabled', true)
ON CONFLICT (tenant_id, key) DO NOTHING;

INSERT INTO categories (id, tenant_id, name, slug)
VALUES ('a73b196b-4c1e-48d8-8c34-3eaf6a11c003',
        'a73b196b-4c1e-48d8-8c34-3eaf6a11c001', 'Demo Clothing', 'demo-clothing')
ON CONFLICT (tenant_id, slug) DO NOTHING;

INSERT INTO products (id, tenant_id, external_id, title, description, price, currency,
                      stock_qty, category_id, images, attributes, status)
VALUES
('a73b196b-4c1e-48d8-8c34-3eaf6a11c010', 'a73b196b-4c1e-48d8-8c34-3eaf6a11c001',
 'DEMO-KURTA', 'DEMO Blue Kurta', 'Demo cotton kurta for testing only.', 2500, 'PKR', 8,
 'a73b196b-4c1e-48d8-8c34-3eaf6a11c003', '[]', '{"color":"blue","fabric":"cotton"}', 'active'),
('a73b196b-4c1e-48d8-8c34-3eaf6a11c011', 'a73b196b-4c1e-48d8-8c34-3eaf6a11c001',
 'DEMO-SHIRT', 'DEMO White Shirt', 'Demo shirt for testing only.', 1800, 'PKR', 5,
 'a73b196b-4c1e-48d8-8c34-3eaf6a11c003', '[]', '{"color":"white"}', 'active'),
('a73b196b-4c1e-48d8-8c34-3eaf6a11c012', 'a73b196b-4c1e-48d8-8c34-3eaf6a11c001',
 'DEMO-JACKET', 'DEMO Black Jacket', 'Out of stock demo item for testing only.', 4200, 'PKR', 0,
 'a73b196b-4c1e-48d8-8c34-3eaf6a11c003', '[]', '{"color":"black"}', 'out_of_stock')
ON CONFLICT (tenant_id, external_id) DO NOTHING;
COMMIT;
