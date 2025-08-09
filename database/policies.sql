-- Row Level Security (RLS) Policies for Restaurant Table Ordering System
-- These policies ensure data security and proper access control

-- Enable RLS on all tables
ALTER TABLE tables ENABLE ROW LEVEL SECURITY;
ALTER TABLE menu_categories ENABLE ROW LEVEL SECURITY;
ALTER TABLE menu_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE waiter_notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE order_status_history ENABLE ROW LEVEL SECURITY;
ALTER TABLE table_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE system_settings ENABLE ROW LEVEL SECURITY;

-- Create policies for tables
-- Allow all authenticated users to read table information
CREATE POLICY "Allow read access to tables" ON tables
    FOR SELECT USING (true);

-- Allow waiters and admins to update table status
CREATE POLICY "Allow waiters to update tables" ON tables
    FOR UPDATE USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('waiter', 'admin')
        )
    );

-- Allow admins to insert/delete tables
CREATE POLICY "Allow admins to manage tables" ON tables
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role = 'admin'
        )
    );

-- Create policies for menu_categories
-- Allow everyone to read menu categories
CREATE POLICY "Allow read access to menu categories" ON menu_categories
    FOR SELECT USING (is_active = true OR auth.role() = 'authenticated');

-- Allow only admins to manage menu categories
CREATE POLICY "Allow admins to manage menu categories" ON menu_categories
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role = 'admin'
        )
    );

-- Create policies for menu_items
-- Allow everyone to read available menu items
CREATE POLICY "Allow read access to menu items" ON menu_items
    FOR SELECT USING (
        is_available = true OR 
        (auth.role() = 'authenticated' AND 
         EXISTS (
             SELECT 1 FROM users 
             WHERE users.id = auth.uid() 
             AND users.role IN ('admin', 'waiter', 'kitchen')
         ))
    );

-- Allow only admins to manage menu items
CREATE POLICY "Allow admins to manage menu items" ON menu_items
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role = 'admin'
        )
    );

-- Create policies for users
-- Users can only see their own profile and other staff members (not customers)
CREATE POLICY "Allow users to read user profiles" ON users
    FOR SELECT USING (
        auth.uid() = id OR 
        (auth.role() = 'authenticated' AND 
         EXISTS (
             SELECT 1 FROM users 
             WHERE users.id = auth.uid() 
             AND users.role IN ('admin', 'waiter', 'kitchen')
         ))
    );

-- Users can update their own profile
CREATE POLICY "Allow users to update own profile" ON users
    FOR UPDATE USING (auth.uid() = id);

-- Only admins can create/delete users
CREATE POLICY "Allow admins to manage users" ON users
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role = 'admin'
        )
    );

-- Create policies for orders
-- Allow table screens to create orders (anonymous access for specific tables)
CREATE POLICY "Allow table screens to create orders" ON orders
    FOR INSERT WITH CHECK (true);

-- Allow staff to read all orders
CREATE POLICY "Allow staff to read orders" ON orders
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter', 'kitchen')
        )
    );

-- Allow waiters to update orders assigned to them or unassigned orders
CREATE POLICY "Allow waiters to update orders" ON orders
    FOR UPDATE USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('waiter', 'admin')
            AND (assigned_waiter_id = auth.uid() OR assigned_waiter_id IS NULL OR users.role = 'admin')
        )
    );

-- Allow kitchen staff to update order status
CREATE POLICY "Allow kitchen to update order status" ON orders
    FOR UPDATE USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('kitchen', 'admin')
        )
    );

-- Create policies for order_items
-- Allow table screens to create order items
CREATE POLICY "Allow table screens to create order items" ON order_items
    FOR INSERT WITH CHECK (true);

-- Allow staff to read all order items
CREATE POLICY "Allow staff to read order items" ON order_items
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter', 'kitchen')
        )
    );

-- Allow staff to update order items
CREATE POLICY "Allow staff to update order items" ON order_items
    FOR UPDATE USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter', 'kitchen')
        )
    );

-- Create policies for waiter_notifications
-- Allow table screens to create notifications
CREATE POLICY "Allow table screens to create notifications" ON waiter_notifications
    FOR INSERT WITH CHECK (true);

-- Allow waiters to read their assigned notifications
CREATE POLICY "Allow waiters to read notifications" ON waiter_notifications
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        (assigned_waiter_id = auth.uid() OR 
         assigned_waiter_id IS NULL OR
         EXISTS (
             SELECT 1 FROM users 
             WHERE users.id = auth.uid() 
             AND users.role = 'admin'
         ))
    );

-- Allow waiters to update their notifications (mark as read)
CREATE POLICY "Allow waiters to update notifications" ON waiter_notifications
    FOR UPDATE USING (
        auth.role() = 'authenticated' AND 
        (assigned_waiter_id = auth.uid() OR 
         EXISTS (
             SELECT 1 FROM users 
             WHERE users.id = auth.uid() 
             AND users.role = 'admin'
         ))
    );

-- Create policies for order_status_history
-- Allow staff to read order history
CREATE POLICY "Allow staff to read order history" ON order_status_history
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter', 'kitchen')
        )
    );

-- Order history is automatically created by triggers, no manual insert needed
CREATE POLICY "Allow system to create order history" ON order_status_history
    FOR INSERT WITH CHECK (true);

-- Create policies for table_sessions
-- Allow staff to read and manage table sessions
CREATE POLICY "Allow staff to read table sessions" ON table_sessions
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter')
        )
    );

-- Allow waiters to manage their assigned table sessions
CREATE POLICY "Allow waiters to manage table sessions" ON table_sessions
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter')
            AND (assigned_waiter_id = auth.uid() OR users.role = 'admin')
        )
    );

-- Create policies for system_settings
-- Allow staff to read system settings
CREATE POLICY "Allow staff to read system settings" ON system_settings
    FOR SELECT USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role IN ('admin', 'waiter', 'kitchen')
        )
    );

-- Allow only admins to manage system settings
CREATE POLICY "Allow admins to manage system settings" ON system_settings
    FOR ALL USING (
        auth.role() = 'authenticated' AND 
        EXISTS (
            SELECT 1 FROM users 
            WHERE users.id = auth.uid() 
            AND users.role = 'admin'
        )
    );

-- Create function to handle table screen authentication
-- This allows table screens to access the system without user authentication
-- by using a device token tied to a specific table
CREATE OR REPLACE FUNCTION authenticate_table_device(device_token_param TEXT, table_number_param INTEGER)
RETURNS BOOLEAN AS $$
DECLARE
    table_exists BOOLEAN;
BEGIN
    -- Check if the device token matches the table
    SELECT EXISTS(
        SELECT 1 FROM tables 
        WHERE device_token = device_token_param 
        AND table_number = table_number_param
        AND status != 'maintenance'
    ) INTO table_exists;
    
    RETURN table_exists;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Create function to get table ID from device token
CREATE OR REPLACE FUNCTION get_table_id_from_device_token(device_token_param TEXT)
RETURNS UUID AS $$
DECLARE
    table_id_result UUID;
BEGIN
    SELECT id INTO table_id_result
    FROM tables 
    WHERE device_token = device_token_param;
    
    RETURN table_id_result;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Create function to assign waiter to table automatically
CREATE OR REPLACE FUNCTION auto_assign_waiter_to_order()
RETURNS TRIGGER AS $$
DECLARE
    available_waiter_id UUID;
    table_waiter_id UUID;
BEGIN
    -- First, check if the table already has an assigned waiter in current session
    SELECT ts.assigned_waiter_id INTO table_waiter_id
    FROM table_sessions ts
    WHERE ts.table_id = NEW.table_id 
    AND ts.session_end IS NULL
    LIMIT 1;
    
    IF table_waiter_id IS NOT NULL THEN
        NEW.assigned_waiter_id := table_waiter_id;
    ELSE
        -- Find an available waiter (least busy)
        SELECT u.id INTO available_waiter_id
        FROM users u
        LEFT JOIN orders o ON u.id = o.assigned_waiter_id 
            AND o.status NOT IN ('served', 'cancelled')
        WHERE u.role = 'waiter' 
        AND u.is_active = true
        GROUP BY u.id
        ORDER BY COUNT(o.id) ASC
        LIMIT 1;
        
        IF available_waiter_id IS NOT NULL THEN
            NEW.assigned_waiter_id := available_waiter_id;
        END IF;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-assign waiter to new orders
CREATE TRIGGER auto_assign_waiter_trigger 
    BEFORE INSERT ON orders 
    FOR EACH ROW 
    EXECUTE FUNCTION auto_assign_waiter_to_order();

-- Create function to send notification when order is placed
CREATE OR REPLACE FUNCTION create_order_notification()
RETURNS TRIGGER AS $$
BEGIN
    -- Create notification for the assigned waiter
    INSERT INTO waiter_notifications (
        table_id, 
        order_id, 
        type, 
        title, 
        message, 
        assigned_waiter_id,
        is_urgent
    ) VALUES (
        NEW.table_id,
        NEW.id,
        'order_placed',
        'New Order - Table ' || (SELECT table_number FROM tables WHERE id = NEW.table_id),
        'A new order has been placed at table ' || (SELECT table_number FROM tables WHERE id = NEW.table_id),
        NEW.assigned_waiter_id,
        false
    );
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to create notification when order is placed
CREATE TRIGGER create_order_notification_trigger 
    AFTER INSERT ON orders 
    FOR EACH ROW 
    EXECUTE FUNCTION create_order_notification();

-- Create function to notify when order status changes to ready
CREATE OR REPLACE FUNCTION notify_order_ready()
RETURNS TRIGGER AS $$
BEGIN
    IF OLD.status != 'ready' AND NEW.status = 'ready' THEN
        INSERT INTO waiter_notifications (
            table_id, 
            order_id, 
            type, 
            title, 
            message, 
            assigned_waiter_id,
            is_urgent
        ) VALUES (
            NEW.table_id,
            NEW.id,
            'order_ready',
            'Order Ready - Table ' || (SELECT table_number FROM tables WHERE id = NEW.table_id),
            'Order ' || NEW.order_number || ' is ready for service',
            NEW.assigned_waiter_id,
            true
        );
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to notify when order is ready
CREATE TRIGGER notify_order_ready_trigger 
    AFTER UPDATE ON orders 
    FOR EACH ROW 
    EXECUTE FUNCTION notify_order_ready();

-- Grant necessary permissions for anonymous access (table screens)
GRANT USAGE ON SCHEMA public TO anon;
GRANT SELECT ON tables TO anon;
GRANT SELECT ON menu_categories TO anon;
GRANT SELECT ON menu_items TO anon;
GRANT INSERT ON orders TO anon;
GRANT INSERT ON order_items TO anon;
GRANT INSERT ON waiter_notifications TO anon;
GRANT EXECUTE ON FUNCTION authenticate_table_device(TEXT, INTEGER) TO anon;
GRANT EXECUTE ON FUNCTION get_table_id_from_device_token(TEXT) TO anon;

-- Grant permissions for authenticated users (staff)
GRANT ALL ON ALL TABLES IN SCHEMA public TO authenticated;
GRANT ALL ON ALL SEQUENCES IN SCHEMA public TO authenticated;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO authenticated;

-- Create indexes for RLS performance
CREATE INDEX idx_users_auth_uid ON users(id) WHERE id = auth.uid();
CREATE INDEX idx_orders_waiter_assignment ON orders(assigned_waiter_id) WHERE assigned_waiter_id IS NOT NULL;
CREATE INDEX idx_notifications_waiter_assignment ON waiter_notifications(assigned_waiter_id) WHERE assigned_waiter_id IS NOT NULL;

-- Comments for documentation
COMMENT ON POLICY "Allow read access to tables" ON tables IS 'Allows all users to view table information';
COMMENT ON POLICY "Allow waiters to update tables" ON tables IS 'Allows waiters and admins to update table status';
COMMENT ON POLICY "Allow table screens to create orders" ON orders IS 'Allows anonymous table screens to place orders';
COMMENT ON FUNCTION authenticate_table_device(TEXT, INTEGER) IS 'Authenticates table screen devices using device token';
COMMENT ON FUNCTION auto_assign_waiter_to_order() IS 'Automatically assigns available waiter to new orders';
COMMENT ON FUNCTION create_order_notification() IS 'Creates notification when new order is placed';

