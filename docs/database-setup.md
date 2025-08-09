# Database Setup Guide

This guide walks you through setting up the Supabase database for the Restaurant Table Ordering System.

## Prerequisites

- Supabase account (free tier is sufficient for development)
- Access to Supabase SQL Editor or psql client

## Quick Setup

### 1. Create Supabase Project

1. Go to [Supabase Dashboard](https://app.supabase.com)
2. Click "New Project"
3. Choose your organization
4. Enter project details:
   - **Name**: `restaurant-ordering-system`
   - **Database Password**: Generate a strong password
   - **Region**: Choose closest to your location
5. Click "Create new project"

### 2. Run Database Scripts

Execute the following scripts in order using the Supabase SQL Editor:

#### Step 1: Create Schema
```sql
-- Copy and paste the contents of database/schema.sql
```

#### Step 2: Set Up Security Policies
```sql
-- Copy and paste the contents of database/policies.sql
```

#### Step 3: Insert Seed Data
```sql
-- Copy and paste the contents of database/seed_data.sql
```

### 3. Configure Authentication

1. Go to **Authentication > Settings** in your Supabase dashboard
2. Configure the following settings:
   - **Site URL**: `http://localhost:3000` (for development)
   - **Redirect URLs**: Add your app URLs
   - **Email Auth**: Enable if needed
   - **Phone Auth**: Disable (not used in this system)

### 4. Enable Realtime

1. Go to **Database > Replication** in your Supabase dashboard
2. Enable realtime for the following tables:
   - `orders`
   - `order_items`
   - `waiter_notifications`
   - `tables`
   - `menu_items`

### 5. Get Connection Details

1. Go to **Settings > API** in your Supabase dashboard
2. Copy the following values:
   - **Project URL**
   - **Project API Key (anon key)**
   - **Project API Key (service_role key)** - for backend only
   - **Database URL** - for direct database connections

## Database Schema Overview

### Core Tables

#### `tables`
- Represents physical restaurant tables
- Tracks table status (available, occupied, reserved, maintenance)
- Stores device tokens for table screen identification

#### `menu_categories` & `menu_items`
- Hierarchical menu structure
- Support for images, allergens, dietary information
- Availability and featured item flags

#### `users`
- Staff authentication (waiters, admins, kitchen staff)
- Role-based access control
- FCM token storage for push notifications

#### `orders` & `order_items`
- Order management with status tracking
- Automatic order number generation
- Price calculations with tax and discounts

#### `waiter_notifications`
- Push notification management
- Different notification types (order_placed, waiter_called, etc.)
- Read status tracking

### Key Features

#### Automatic Order Numbers
Orders automatically get unique numbers in format: `YYYYMMDD0001`

#### Waiter Auto-Assignment
New orders are automatically assigned to the least busy available waiter.

#### Real-time Triggers
- Order status changes trigger notifications
- Order totals are automatically calculated
- Status history is automatically logged

#### Row Level Security (RLS)
- Table screens can place orders without authentication
- Staff can only access relevant data based on their role
- Admins have full access to all data

## Environment Variables

Add these to your application's environment configuration:

```env
# Supabase Configuration
SUPABASE_URL=your_project_url
SUPABASE_ANON_KEY=your_anon_key
SUPABASE_SERVICE_ROLE_KEY=your_service_role_key

# Database Direct Connection (for backend)
DATABASE_URL=postgresql://postgres:password@db.project.supabase.co:5432/postgres
```

## Testing the Setup

### 1. Verify Tables Created
```sql
SELECT table_name 
FROM information_schema.tables 
WHERE table_schema = 'public' 
ORDER BY table_name;
```

### 2. Check Seed Data
```sql
-- Check menu items
SELECT c.name as category, COUNT(m.id) as item_count
FROM menu_categories c
LEFT JOIN menu_items m ON c.id = m.category_id
GROUP BY c.name
ORDER BY c.display_order;

-- Check tables
SELECT table_number, status, capacity 
FROM tables 
ORDER BY table_number;

-- Check users
SELECT email, role, full_name 
FROM users;
```

### 3. Test Realtime Subscriptions
```javascript
// Test in browser console on Supabase dashboard
const { createClient } = supabase
const supabaseClient = createClient('YOUR_URL', 'YOUR_ANON_KEY')

// Subscribe to order changes
const subscription = supabaseClient
  .channel('orders')
  .on('postgres_changes', 
    { event: '*', schema: 'public', table: 'orders' }, 
    (payload) => console.log('Order change:', payload)
  )
  .subscribe()
```

## Backup and Restore

### Create Backup
```bash
# Using pg_dump
pg_dump "postgresql://postgres:password@db.project.supabase.co:5432/postgres" > backup.sql

# Or use Supabase CLI
supabase db dump --file backup.sql
```

### Restore from Backup
```bash
# Using psql
psql "postgresql://postgres:password@db.project.supabase.co:5432/postgres" < backup.sql

# Or use Supabase CLI
supabase db reset --file backup.sql
```

## Performance Optimization

### Recommended Indexes
The schema includes optimized indexes for:
- Order lookups by table and status
- Menu item searches by category
- Notification queries by waiter
- User authentication lookups

### Query Optimization Tips
1. Always filter by `is_available = true` for menu items
2. Use table status filters for active tables
3. Limit notification queries to unread items
4. Use order status indexes for kitchen displays

## Troubleshooting

### Common Issues

#### RLS Policies Not Working
- Ensure you're using the correct API key (anon vs service_role)
- Check that policies are enabled on all tables
- Verify user roles are set correctly

#### Realtime Not Working
- Enable realtime replication for required tables
- Check that your client is properly subscribed
- Verify network connectivity and websocket support

#### Slow Queries
- Check that indexes are being used with `EXPLAIN ANALYZE`
- Consider adding composite indexes for complex queries
- Monitor query performance in Supabase dashboard

#### Authentication Issues
- Verify JWT tokens are valid
- Check that user exists in users table
- Ensure RLS policies allow the operation

### Getting Help

1. Check Supabase documentation: https://supabase.com/docs
2. Review the schema comments for table/column purposes
3. Use Supabase dashboard logs for debugging
4. Test queries in the SQL editor before using in code

## Migration Strategy

For production deployments:

1. **Development**: Use seed data for testing
2. **Staging**: Copy production schema, use test data
3. **Production**: Run schema only, import real menu data
4. **Updates**: Use Supabase migrations for schema changes

### Creating Migrations
```bash
# Generate migration file
supabase migration new add_new_feature

# Apply migrations
supabase db push
```

## Security Considerations

1. **Never expose service_role key** in frontend applications
2. **Use RLS policies** to restrict data access
3. **Validate input** in application layer before database
4. **Monitor access logs** for suspicious activity
5. **Regular backups** of production data
6. **Use environment variables** for all credentials

---

For more detailed information about specific tables or functions, refer to the inline comments in the schema files.

