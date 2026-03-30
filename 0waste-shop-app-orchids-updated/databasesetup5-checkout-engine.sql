-- ==========================================
-- DATABASE SETUP 5: CHECKOUT ENGINE
-- Atomic order placement via RPC function
-- Jalankan di Supabase SQL Editor
-- ==========================================

-- 1. Fungsi place_order — atomic: cek stok → insert order → kurangi stok → sold_out jika habis
CREATE OR REPLACE FUNCTION place_order(
  p_customer_id   UUID,
  p_product_id    UUID,
  p_qty           INTEGER,
  p_method        TEXT,
  p_payment       TEXT,
  p_total         DECIMAL
)
RETURNS JSON
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  v_product       RECORD;
  v_new_stock     INTEGER;
  v_order_id      UUID;
  v_result        JSON;
BEGIN
  -- Lock baris produk agar tidak ada race condition
  SELECT id, name, quantity, stock, status
  INTO v_product
  FROM products
  WHERE id = p_product_id
  FOR UPDATE;

  -- Cek produk ada
  IF NOT FOUND THEN
    RETURN json_build_object('success', false, 'error', 'Produk tidak ditemukan.');
  END IF;

  -- Cek status sold_out
  IF v_product.status = 'sold_out' THEN
    RETURN json_build_object('success', false, 'error', 'Produk sudah habis terjual.');
  END IF;

  -- Cek stok (gunakan kolom quantity atau stock, mana yang ada)
  DECLARE
    v_current_stock INTEGER;
  BEGIN
    v_current_stock := COALESCE(v_product.quantity, v_product.stock, 1);
    IF v_current_stock < p_qty THEN
      RETURN json_build_object(
        'success', false,
        'error', format('Stok tidak cukup. Tersisa %s item.', v_current_stock)
      );
    END IF;
    v_new_stock := v_current_stock - p_qty;
  END;

  -- Insert order
  INSERT INTO orders (
    customer_id, product_id, method,
    total_price, payment_method, payment_status, status,
    shipping_fee
  )
  VALUES (
    p_customer_id, p_product_id, p_method,
    p_total, p_payment, 'paid', 'pending',
    CASE WHEN p_method = 'delivery' THEN 5000 ELSE 0 END
  )
  RETURNING id INTO v_order_id;

  -- Update stok + sold_out jika habis
  UPDATE products
  SET
    quantity    = v_new_stock,
    stock       = v_new_stock,
    status      = CASE WHEN v_new_stock <= 0 THEN 'sold_out' ELSE status END
  WHERE id = p_product_id;

  RETURN json_build_object(
    'success',    true,
    'order_id',   v_order_id,
    'remaining',  v_new_stock
  );
END;
$$;

-- 2. Fungsi cancel_order — kembalikan stok + update status
CREATE OR REPLACE FUNCTION cancel_order(
  p_order_id    UUID,
  p_user_id     UUID
)
RETURNS JSON
LANGUAGE plpgsql
SECURITY DEFINER
AS $$
DECLARE
  v_order   RECORD;
  v_product RECORD;
BEGIN
  -- Ambil order + validasi pemilik
  SELECT o.*, p.quantity, p.stock, p.status AS product_status
  INTO v_order
  FROM orders o
  JOIN products p ON p.id = o.product_id
  WHERE o.id = p_order_id AND o.customer_id = p_user_id
  FOR UPDATE;

  IF NOT FOUND THEN
    RETURN json_build_object('success', false, 'error', 'Pesanan tidak ditemukan.');
  END IF;

  IF v_order.status NOT IN ('pending') THEN
    RETURN json_build_object('success', false, 'error', 'Pesanan tidak bisa dibatalkan (sudah diproses).');
  END IF;

  -- Update status order
  UPDATE orders SET status = 'cancelled' WHERE id = p_order_id;

  -- Kembalikan stok + buka kembali produk jika sold_out
  UPDATE products
  SET
    quantity = COALESCE(quantity, 0) + 1,
    stock    = COALESCE(stock, 0) + 1,
    status   = CASE WHEN status = 'sold_out' THEN 'available' ELSE status END
  WHERE id = v_order.product_id;

  RETURN json_build_object('success', true);
END;
$$;

-- 3. Grant execute ke authenticated users
GRANT EXECUTE ON FUNCTION place_order TO authenticated;
GRANT EXECUTE ON FUNCTION cancel_order TO authenticated;
