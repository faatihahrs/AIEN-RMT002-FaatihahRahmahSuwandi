-- Scoped read-only view of stock confirmation for merchant assistant tools.
BEGIN;
CREATE OR REPLACE FUNCTION ops.merchant_stock_status(scope text,requested text,requested_sku text DEFAULT '')
RETURNS TABLE(merchant_id text,sku text,name text,qty integer,saved_qty integer,available_qty integer,
 synced_at timestamptz,confirmed boolean,confirmed_at timestamptz,last_success timestamptz,stock_status text)
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,core,ops AS $$
 WITH permitted AS (SELECT ops.authorized_merchant(scope,requested) AS merchant_id)
 SELECT s.merchant_id,p.sku,p.name,s.qty,s.qty,
 CASE WHEN g.state='confirmed' AND c.confirmed AND m.active THEN s.qty ELSE NULL END,
 s.synced_at,coalesce(g.state='confirmed' AND c.confirmed AND m.active,false),c.confirmed_at,g.last_success,
 CASE WHEN NOT coalesce(g.state='confirmed' AND c.confirmed AND m.active,false) THEN 'unconfirmed'
 WHEN s.qty=0 THEN 'habis' WHEN s.qty<=5 THEN 'tipis' ELSE 'cukup' END
 FROM core.merchant_stock s JOIN core.products p USING(product_id)
 JOIN core.merchants m ON m.merchant_id=s.merchant_id
 JOIN permitted t ON t.merchant_id=s.merchant_id
 LEFT JOIN ops.stock_gate g ON g.merchant_id=s.merchant_id
 LEFT JOIN ops.product_confirmation c ON c.merchant_id=s.merchant_id AND c.product_id=s.product_id
 WHERE nullif(btrim(requested_sku),'') IS NULL OR p.sku=upper(btrim(requested_sku))
 ORDER BY p.sku;
$$;
REVOKE ALL ON FUNCTION ops.merchant_stock_status(text,text,text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION ops.merchant_stock_status(text,text,text) TO mcp_reader,ops_writer;
COMMIT;
