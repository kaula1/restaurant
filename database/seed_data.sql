-- Seed data for Restaurant Table Ordering System
-- This file contains sample data for testing and development

-- Insert system settings
INSERT INTO system_settings (key, value, description) VALUES
('restaurant_name', 'The Golden Fork', 'Name of the restaurant'),
('tax_rate', '0.10', 'Tax rate as decimal (10%)'),
('service_charge', '0.05', 'Service charge as decimal (5%)'),
('currency', 'USD', 'Currency code'),
('timezone', 'America/New_York', 'Restaurant timezone'),
('order_timeout', '30', 'Order timeout in minutes'),
('kitchen_display_refresh', '5', 'Kitchen display refresh interval in seconds'),
('max_table_capacity', '12', 'Maximum capacity per table'),
('enable_notifications', 'true', 'Enable push notifications'),
('enable_offline_mode', 'true', 'Enable offline mode for table apps');

-- Insert tables
INSERT INTO tables (table_number, capacity, status, location_description) VALUES
(1, 2, 'available', 'Window side, romantic setting'),
(2, 4, 'available', 'Center area, family friendly'),
(3, 4, 'available', 'Near entrance, quick service'),
(4, 6, 'available', 'Corner booth, private dining'),
(5, 2, 'available', 'Bar area, casual dining'),
(6, 8, 'available', 'Large table, group dining'),
(7, 4, 'available', 'Patio area, outdoor seating'),
(8, 4, 'available', 'Quiet corner, business meetings'),
(9, 2, 'available', 'Counter seating, quick meals'),
(10, 6, 'available', 'Family section, kid-friendly'),
(11, 4, 'maintenance', 'Currently under maintenance'),
(12, 4, 'available', 'VIP section, premium service');

-- Insert menu categories
INSERT INTO menu_categories (name, description, display_order, image_url) VALUES
('Appetizers', 'Start your meal with our delicious appetizers', 1, 'https://images.unsplash.com/photo-1541014741259-de529411b96a?w=400'),
('Salads', 'Fresh and healthy salad options', 2, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400'),
('Soups', 'Warm and comforting soup selections', 3, 'https://images.unsplash.com/photo-1547592180-85f173990554?w=400'),
('Main Courses', 'Our signature main dishes', 4, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400'),
('Pasta', 'Authentic Italian pasta dishes', 5, 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400'),
('Seafood', 'Fresh seafood specialties', 6, 'https://images.unsplash.com/photo-1559847844-d721426d6edc?w=400'),
('Steaks & Grills', 'Premium steaks and grilled items', 7, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400'),
('Vegetarian', 'Plant-based delicious options', 8, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400'),
('Desserts', 'Sweet endings to your meal', 9, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400'),
('Beverages', 'Refreshing drinks and beverages', 10, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400');

-- Get category IDs for menu items
DO $$
DECLARE
    appetizers_id UUID;
    salads_id UUID;
    soups_id UUID;
    mains_id UUID;
    pasta_id UUID;
    seafood_id UUID;
    steaks_id UUID;
    vegetarian_id UUID;
    desserts_id UUID;
    beverages_id UUID;
BEGIN
    SELECT id INTO appetizers_id FROM menu_categories WHERE name = 'Appetizers';
    SELECT id INTO salads_id FROM menu_categories WHERE name = 'Salads';
    SELECT id INTO soups_id FROM menu_categories WHERE name = 'Soups';
    SELECT id INTO mains_id FROM menu_categories WHERE name = 'Main Courses';
    SELECT id INTO pasta_id FROM menu_categories WHERE name = 'Pasta';
    SELECT id INTO seafood_id FROM menu_categories WHERE name = 'Seafood';
    SELECT id INTO steaks_id FROM menu_categories WHERE name = 'Steaks & Grills';
    SELECT id INTO vegetarian_id FROM menu_categories WHERE name = 'Vegetarian';
    SELECT id INTO desserts_id FROM menu_categories WHERE name = 'Desserts';
    SELECT id INTO beverages_id FROM menu_categories WHERE name = 'Beverages';

    -- Insert appetizers
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (appetizers_id, 'Buffalo Wings', 'Crispy chicken wings tossed in spicy buffalo sauce, served with celery and blue cheese dip', 12.99, 'https://images.unsplash.com/photo-1608039755401-742074f0548d?w=400', 15, ARRAY['dairy'], ARRAY['gluten-free available'], 1, true),
    (appetizers_id, 'Mozzarella Sticks', 'Golden fried mozzarella cheese sticks with marinara sauce', 9.99, 'https://images.unsplash.com/photo-1531749668029-2db88e4276c7?w=400', 10, ARRAY['dairy', 'gluten'], ARRAY[], 2, false),
    (appetizers_id, 'Calamari Rings', 'Crispy fried squid rings with spicy aioli dipping sauce', 14.99, 'https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?w=400', 12, ARRAY['seafood', 'gluten'], ARRAY[], 3, false),
    (appetizers_id, 'Spinach Artichoke Dip', 'Creamy spinach and artichoke dip served with tortilla chips', 11.99, 'https://images.unsplash.com/photo-1541014741259-de529411b96a?w=400', 8, ARRAY['dairy'], ARRAY['vegetarian'], 4, false),
    (appetizers_id, 'Loaded Nachos', 'Crispy tortilla chips topped with cheese, jalapeños, sour cream, and guacamole', 13.99, 'https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=400', 10, ARRAY['dairy'], ARRAY['vegetarian'], 5, true);

    -- Insert salads
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (salads_id, 'Caesar Salad', 'Crisp romaine lettuce with parmesan cheese, croutons, and caesar dressing', 10.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 8, ARRAY['dairy', 'eggs', 'gluten'], ARRAY['vegetarian'], 1, true),
    (salads_id, 'Greek Salad', 'Mixed greens with feta cheese, olives, tomatoes, and Greek dressing', 12.99, 'https://images.unsplash.com/photo-1540420773420-3366772f4999?w=400', 10, ARRAY['dairy'], ARRAY['vegetarian', 'gluten-free'], 2, false),
    (salads_id, 'Grilled Chicken Salad', 'Mixed greens topped with grilled chicken breast, avocado, and balsamic vinaigrette', 15.99, 'https://images.unsplash.com/photo-1546793665-c74683f339c1?w=400', 15, ARRAY[], ARRAY['gluten-free'], 3, false),
    (salads_id, 'Quinoa Power Bowl', 'Quinoa with roasted vegetables, chickpeas, and tahini dressing', 13.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 12, ARRAY['sesame'], ARRAY['vegan', 'gluten-free'], 4, true);

    -- Insert soups
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (soups_id, 'Tomato Basil Soup', 'Creamy tomato soup with fresh basil, served with garlic bread', 8.99, 'https://images.unsplash.com/photo-1547592180-85f173990554?w=400', 5, ARRAY['dairy', 'gluten'], ARRAY['vegetarian'], 1, false),
    (soups_id, 'Chicken Noodle Soup', 'Classic chicken soup with vegetables and egg noodles', 9.99, 'https://images.unsplash.com/photo-1547592180-85f173990554?w=400', 5, ARRAY['gluten', 'eggs'], ARRAY[], 2, false),
    (soups_id, 'French Onion Soup', 'Rich onion broth topped with melted gruyere cheese and croutons', 11.99, 'https://images.unsplash.com/photo-1547592180-85f173990554?w=400', 8, ARRAY['dairy', 'gluten'], ARRAY['vegetarian'], 3, true),
    (soups_id, 'Seafood Chowder', 'Creamy chowder with fresh seafood and vegetables', 14.99, 'https://images.unsplash.com/photo-1547592180-85f173990554?w=400', 10, ARRAY['seafood', 'dairy'], ARRAY[], 4, false);

    -- Insert main courses
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (mains_id, 'Grilled Chicken Breast', 'Herb-marinated chicken breast with roasted vegetables and mashed potatoes', 18.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 25, ARRAY['dairy'], ARRAY['gluten-free'], 1, true),
    (mains_id, 'BBQ Ribs', 'Slow-cooked pork ribs with BBQ sauce, coleslaw, and fries', 24.99, 'https://images.unsplash.com/photo-1544025162-d76694265947?w=400', 30, ARRAY[], ARRAY[], 2, true),
    (mains_id, 'Fish and Chips', 'Beer-battered cod with crispy fries and tartar sauce', 16.99, 'https://images.unsplash.com/photo-1544025162-d76694265947?w=400', 20, ARRAY['seafood', 'gluten'], ARRAY[], 3, false),
    (mains_id, 'Lamb Chops', 'Grilled lamb chops with mint sauce and roasted potatoes', 28.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 25, ARRAY[], ARRAY['gluten-free'], 4, true);

    -- Insert pasta dishes
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (pasta_id, 'Spaghetti Carbonara', 'Classic Italian pasta with eggs, pancetta, and parmesan cheese', 16.99, 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400', 18, ARRAY['gluten', 'eggs', 'dairy'], ARRAY[], 1, true),
    (pasta_id, 'Fettuccine Alfredo', 'Creamy alfredo sauce with fettuccine pasta and grilled chicken', 17.99, 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400', 15, ARRAY['gluten', 'dairy'], ARRAY[], 2, false),
    (pasta_id, 'Penne Arrabbiata', 'Spicy tomato sauce with penne pasta and fresh herbs', 14.99, 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400', 12, ARRAY['gluten'], ARRAY['vegan available'], 3, false),
    (pasta_id, 'Seafood Linguine', 'Linguine pasta with mixed seafood in white wine sauce', 22.99, 'https://images.unsplash.com/photo-1551183053-bf91a1d81141?w=400', 20, ARRAY['gluten', 'seafood'], ARRAY[], 4, true);

    -- Insert seafood
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (seafood_id, 'Grilled Salmon', 'Atlantic salmon with lemon herb butter and asparagus', 24.99, 'https://images.unsplash.com/photo-1559847844-d721426d6edc?w=400', 20, ARRAY['seafood'], ARRAY['gluten-free'], 1, true),
    (seafood_id, 'Lobster Tail', 'Grilled lobster tail with garlic butter and seasonal vegetables', 34.99, 'https://images.unsplash.com/photo-1559847844-d721426d6edc?w=400', 25, ARRAY['seafood', 'dairy'], ARRAY['gluten-free'], 2, true),
    (seafood_id, 'Shrimp Scampi', 'Jumbo shrimp in garlic white wine sauce over rice', 21.99, 'https://images.unsplash.com/photo-1559847844-d721426d6edc?w=400', 15, ARRAY['seafood'], ARRAY['gluten-free'], 3, false),
    (seafood_id, 'Fish Tacos', 'Grilled fish tacos with cabbage slaw and chipotle mayo', 15.99, 'https://images.unsplash.com/photo-1559847844-d721426d6edc?w=400', 12, ARRAY['seafood', 'gluten'], ARRAY[], 4, false);

    -- Insert steaks and grills
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (steaks_id, 'Ribeye Steak', '12oz ribeye steak grilled to perfection with garlic mashed potatoes', 32.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 25, ARRAY['dairy'], ARRAY['gluten-free'], 1, true),
    (steaks_id, 'Filet Mignon', '8oz tender filet mignon with red wine reduction', 38.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 20, ARRAY[], ARRAY['gluten-free'], 2, true),
    (steaks_id, 'New York Strip', '10oz NY strip steak with herb butter and roasted vegetables', 29.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 22, ARRAY['dairy'], ARRAY['gluten-free'], 3, false),
    (steaks_id, 'Grilled Portobello', 'Large portobello mushroom with balsamic glaze and quinoa', 18.99, 'https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400', 15, ARRAY[], ARRAY['vegan', 'gluten-free'], 4, false);

    -- Insert vegetarian options
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (vegetarian_id, 'Veggie Burger', 'House-made veggie patty with avocado and sweet potato fries', 14.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 15, ARRAY['gluten'], ARRAY['vegetarian', 'vegan available'], 1, true),
    (vegetarian_id, 'Eggplant Parmesan', 'Breaded eggplant with marinara sauce and mozzarella cheese', 16.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 20, ARRAY['gluten', 'dairy', 'eggs'], ARRAY['vegetarian'], 2, false),
    (vegetarian_id, 'Stuffed Bell Peppers', 'Bell peppers stuffed with quinoa, vegetables, and herbs', 15.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 25, ARRAY[], ARRAY['vegan', 'gluten-free'], 3, false),
    (vegetarian_id, 'Mushroom Risotto', 'Creamy arborio rice with wild mushrooms and parmesan', 17.99, 'https://images.unsplash.com/photo-1512621776951-a57141f2eefd?w=400', 22, ARRAY['dairy'], ARRAY['vegetarian', 'gluten-free'], 4, true);

    -- Insert desserts
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (desserts_id, 'Chocolate Lava Cake', 'Warm chocolate cake with molten center and vanilla ice cream', 8.99, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400', 12, ARRAY['gluten', 'dairy', 'eggs'], ARRAY['vegetarian'], 1, true),
    (desserts_id, 'Tiramisu', 'Classic Italian dessert with coffee-soaked ladyfingers and mascarpone', 7.99, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400', 5, ARRAY['gluten', 'dairy', 'eggs'], ARRAY['vegetarian'], 2, true),
    (desserts_id, 'New York Cheesecake', 'Rich and creamy cheesecake with berry compote', 6.99, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400', 5, ARRAY['gluten', 'dairy', 'eggs'], ARRAY['vegetarian'], 3, false),
    (desserts_id, 'Apple Pie', 'Traditional apple pie with cinnamon and vanilla ice cream', 6.99, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400', 8, ARRAY['gluten', 'dairy'], ARRAY['vegetarian'], 4, false),
    (desserts_id, 'Gelato Selection', 'Three scoops of artisanal gelato - vanilla, chocolate, and strawberry', 5.99, 'https://images.unsplash.com/photo-1551024506-0bccd828d307?w=400', 3, ARRAY['dairy'], ARRAY['vegetarian', 'gluten-free'], 5, false);

    -- Insert beverages
    INSERT INTO menu_items (category_id, name, description, price, image_url, preparation_time, allergens, dietary_info, display_order, is_featured) VALUES
    (beverages_id, 'Fresh Orange Juice', 'Freshly squeezed orange juice', 4.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 2, ARRAY[], ARRAY['vegan', 'gluten-free'], 1, false),
    (beverages_id, 'Coffee', 'Freshly brewed coffee - regular or decaf', 2.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 3, ARRAY[], ARRAY['vegan', 'gluten-free'], 2, false),
    (beverages_id, 'Iced Tea', 'Refreshing iced tea with lemon', 2.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 2, ARRAY[], ARRAY['vegan', 'gluten-free'], 3, false),
    (beverages_id, 'Soft Drinks', 'Coca-Cola, Pepsi, Sprite, Orange Fanta', 2.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 1, ARRAY[], ARRAY['vegan', 'gluten-free'], 4, false),
    (beverages_id, 'Sparkling Water', 'San Pellegrino sparkling water', 3.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 1, ARRAY[], ARRAY['vegan', 'gluten-free'], 5, false),
    (beverages_id, 'House Wine', 'Red or white wine by the glass', 7.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 2, ARRAY[], ARRAY['vegan', 'gluten-free'], 6, false),
    (beverages_id, 'Craft Beer', 'Local craft beer selection', 5.99, 'https://images.unsplash.com/photo-1544145945-f90425340c7e?w=400', 2, ARRAY['gluten'], ARRAY[], 7, false);

END $$;

-- Insert sample users (waiters and admin)
-- Note: In production, passwords should be properly hashed
INSERT INTO users (email, password_hash, full_name, role, phone_number) VALUES
('admin@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/VcSAg/9u2', 'Restaurant Admin', 'admin', '+1-555-0100'),
('waiter1@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/VcSAg/9u2', 'John Smith', 'waiter', '+1-555-0101'),
('waiter2@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/VcSAg/9u2', 'Sarah Johnson', 'waiter', '+1-555-0102'),
('waiter3@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/VcSAg/9u2', 'Mike Davis', 'waiter', '+1-555-0103'),
('kitchen@restaurant.com', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/VcSAg/9u2', 'Kitchen Staff', 'kitchen', '+1-555-0104');

-- Note: Default password for all users is 'password123' 
-- In production, users should change their passwords on first login

-- Insert some sample table sessions (for testing)
DO $$
DECLARE
    table1_id UUID;
    table2_id UUID;
    waiter1_id UUID;
    waiter2_id UUID;
BEGIN
    SELECT id INTO table1_id FROM tables WHERE table_number = 1;
    SELECT id INTO table2_id FROM tables WHERE table_number = 2;
    SELECT id INTO waiter1_id FROM users WHERE email = 'waiter1@restaurant.com';
    SELECT id INTO waiter2_id FROM users WHERE email = 'waiter2@restaurant.com';

    INSERT INTO table_sessions (table_id, customer_count, assigned_waiter_id) VALUES
    (table1_id, 2, waiter1_id),
    (table2_id, 4, waiter2_id);

    -- Update table status to occupied
    UPDATE tables SET status = 'occupied' WHERE id IN (table1_id, table2_id);
END $$;

-- Create some sample orders for testing
DO $$
DECLARE
    table1_id UUID;
    table2_id UUID;
    waiter1_id UUID;
    waiter2_id UUID;
    order1_id UUID;
    order2_id UUID;
    wings_id UUID;
    caesar_id UUID;
    ribeye_id UUID;
    pasta_id UUID;
BEGIN
    SELECT id INTO table1_id FROM tables WHERE table_number = 1;
    SELECT id INTO table2_id FROM tables WHERE table_number = 2;
    SELECT id INTO waiter1_id FROM users WHERE email = 'waiter1@restaurant.com';
    SELECT id INTO waiter2_id FROM users WHERE email = 'waiter2@restaurant.com';
    
    SELECT id INTO wings_id FROM menu_items WHERE name = 'Buffalo Wings';
    SELECT id INTO caesar_id FROM menu_items WHERE name = 'Caesar Salad';
    SELECT id INTO ribeye_id FROM menu_items WHERE name = 'Ribeye Steak';
    SELECT id INTO pasta_id FROM menu_items WHERE name = 'Spaghetti Carbonara';

    -- Create first order
    INSERT INTO orders (table_id, status, assigned_waiter_id, special_instructions) 
    VALUES (table1_id, 'in_kitchen', waiter1_id, 'Extra spicy wings please')
    RETURNING id INTO order1_id;

    -- Add items to first order
    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES
    (order1_id, wings_id, 1, 12.99, 12.99),
    (order1_id, caesar_id, 2, 10.99, 21.98);

    -- Create second order
    INSERT INTO orders (table_id, status, assigned_waiter_id) 
    VALUES (table2_id, 'received', waiter2_id)
    RETURNING id INTO order2_id;

    -- Add items to second order
    INSERT INTO order_items (order_id, menu_item_id, quantity, unit_price, total_price) VALUES
    (order2_id, ribeye_id, 2, 32.99, 65.98),
    (order2_id, pasta_id, 1, 16.99, 16.99);

    -- Create some notifications
    INSERT INTO waiter_notifications (table_id, order_id, type, title, message, assigned_waiter_id) VALUES
    (table1_id, order1_id, 'order_placed', 'New Order - Table 1', 'Table 1 has placed a new order', waiter1_id),
    (table2_id, order2_id, 'order_placed', 'New Order - Table 2', 'Table 2 has placed a new order', waiter2_id),
    (table1_id, NULL, 'waiter_called', 'Waiter Requested - Table 1', 'Table 1 is requesting assistance', waiter1_id);
END $$;

