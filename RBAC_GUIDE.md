# Role-Based Access Control (RBAC) Implementation Guide

## Overview
The EB Monitoring System now includes a comprehensive Role-Based Access Control system with three distinct user roles, each with specific permissions and access levels.

---

## User Roles

### 1. **Admin** 🛡️
**Full System Access**

**Permissions:**
- ✅ View Dashboard with all KPIs and charts
- ✅ View ALL stores (no restrictions)
- ✅ Create, Edit, and Delete stores
- ✅ View ALL EB readings (all stores)
- ✅ Create, Edit, and Delete EB readings for any store
- ✅ View tariff rates
- ✅ Access Django Admin panel
- ✅ Manage user profiles and store assignments

**Use Case:** System administrators, IT managers, or business owners who need complete control over the system.

---

### 2. **Store Manager** 🏪
**Limited to Assigned Stores**

**Permissions:**
- ✅ View Dashboard (filtered to assigned stores only)
- ✅ View assigned stores (read-only)
- ❌ Cannot create, edit, or delete stores
- ✅ View EB readings for assigned stores only
- ✅ Create new EB readings for assigned stores
- ✅ Edit and Delete EB readings for assigned stores
- ✅ View tariff rates
- ❌ Cannot access Django Admin panel

**Sidebar Menu:**
- Dashboard
- Stores (view only)
- EB Readings
- Tariff Rates

**Use Case:** Store managers who need to monitor and manage electricity consumption for their specific stores.

---

### 3. **Technician** 🔧
**Entry Only Access**

**Permissions:**
- ❌ Cannot access Dashboard
- ❌ Cannot view stores list
- ✅ Can only access EB Readings
- ✅ Create new EB readings for assigned stores
- ❌ Cannot edit or delete existing readings
- ❌ Cannot view tariff rates
- ❌ Cannot access Django Admin panel

**Sidebar Menu:**
- EB Readings (only menu item visible)

**Use Case:** Field technicians who only need to enter daily electricity readings for their assigned stores.

---

## Access Control Matrix

| Feature | Admin | Store Manager | Technician |
|---------|-------|---------------|------------|
| Dashboard | ✅ Full | ✅ Assigned Stores | ❌ |
| View All Stores | ✅ | ❌ | ❌ |
| View Assigned Stores | ✅ | ✅ | ❌ |
| Create/Edit/Delete Stores | ✅ | ❌ | ❌ |
| View All Readings | ✅ | ❌ | ❌ |
| View Assigned Store Readings | ✅ | ✅ | ✅ |
| Create Readings | ✅ | ✅ | ✅ |
| Edit Readings | ✅ | ✅ | ❌ |
| Delete Readings | ✅ | ✅ | ❌ |
| View Tariff Rates | ✅ | ✅ | ❌ |
| Django Admin Access | ✅ | ❌ | ❌ |

---

## How to Assign Roles and Stores

### Option 1: Django Admin Panel (Recommended)

1. **Login as Admin**
   - Go to: `http://localhost:8000/admin/`
   - Use admin credentials

2. **Create a User**
   - Navigate to: **Users** → **Add User**
   - Enter username and password
   - Click **Save and continue editing**
   - Fill in First Name, Last Name, Email (optional)
   - **Do NOT check "Staff status" or "Superuser status"**
   - Click **Save**

3. **Create User Profile**
   - Navigate to: **User Profiles** → **Add User Profile**
   - Select the user you just created
   - Choose Role:
     - `Admin` - Full access
     - `Store Manager` - Assigned stores only
     - `Technician` - Entry only
   - Select **Assigned Stores** (use Ctrl/Cmd + Click to select multiple)
     - *Note: Not needed for Admin role*
   - Add Phone Number (optional)
   - Click **Save**

4. **User is Ready!**
   - User can now login at: `http://localhost:8000/login/`

### Option 2: Management Command

```bash
# Create sample users (from project root)
python manage.py seed_users

# This creates:
# - admin (Admin role) - password: admin123
# - manager1 (Store Manager) - password: manager123
# - tech1 (Technician) - password: tech123
```

---

## Testing the Roles

### Test Admin Access
```
Username: admin
Password: admin123
```
**Expected Behavior:**
- Full sidebar menu visible (Dashboard, Stores, EB Readings, Tariff Rates)
- Can create/edit/delete stores
- Can create/edit/delete readings for any store
- Dashboard shows all stores

### Test Store Manager Access
```
Username: manager1
Password: manager123
```
**Expected Behavior:**
- Full sidebar menu visible
- Can view stores (no create/edit/delete buttons)
- Can create/edit/delete readings for assigned stores only
- Dashboard shows assigned stores only

### Test Technician Access
```
Username: tech1
Password: tech123
```
**Expected Behavior:**
- Only "EB Readings" visible in sidebar
- Accessing dashboard/stores/tariffs redirects to EB Readings
- Can create readings for assigned stores
- Cannot edit or delete readings (no buttons shown)
- "View only" label shown in actions column

---

## Technical Implementation

### Models
- **UserProfile** model extends Django's User model
- **Role choices:** ADMIN, STORE_MANAGER, TECHNICIAN
- **ManyToMany relationship** with Store model for assignments

### Decorators
```python
@admin_required              # Admin only
@manager_or_admin_required   # Admin or Manager
@login_required              # All authenticated users
```

### View-Level Protection
- Dashboard redirects technicians to reading list
- Store views redirect technicians
- Edit/Delete reading views check permissions
- Form querysets filtered by accessible stores

### Template-Level Protection
```django
{% if user.profile.is_admin %}
    <!-- Admin-only content -->
{% elif user.profile.is_store_manager %}
    <!-- Manager content -->
{% elif user.profile.is_technician %}
    <!-- Technician content -->
{% endif %}
```

---

## Security Features

1. **Login Required:** All pages require authentication
2. **Role Validation:** Middleware checks user profile exists
3. **Store Access Control:** Users can only see assigned stores
4. **Action Permissions:** Edit/Delete buttons hidden based on role
5. **View-Level Checks:** Server-side validation of permissions
6. **Automatic Redirects:** Unauthorized access redirected to allowed pages
7. **Permission Denied Errors:** Raise 403 for unauthorized actions

---

## Common Scenarios

### Scenario 1: Add a new technician for Store A
1. Create user in Django Admin
2. Create profile with role "Technician"
3. Assign "Store A" to the technician
4. Technician can now login and enter readings for Store A only

### Scenario 2: Manager needs access to multiple stores
1. Edit manager's user profile
2. In "Assigned Stores", select multiple stores (Ctrl/Cmd + Click)
3. Save - Manager can now see all assigned stores in dashboard and readings

### Scenario 3: Promote technician to manager
1. Edit technician's user profile
2. Change role from "Technician" to "Store Manager"
3. Save - User now has manager permissions

### Scenario 4: Remove store access
1. Edit user profile
2. Remove stores from "Assigned Stores"
3. Save - User can no longer see those stores

---

## Troubleshooting

### User can't login
- Check if UserProfile exists for the user
- Verify profile has a role assigned
- Check if assigned stores exist (for Manager/Technician)

### User sees empty dashboard
- Check if stores are assigned to the user profile
- Verify stores are marked as "Active"
- Check if readings exist for assigned stores

### Permission Denied error
- Verify user is trying to access pages allowed for their role
- Check if they have access to the specific store
- Ensure UserProfile exists

### Technician sees full menu
- Clear browser cache
- Check template has role-based conditionals
- Verify user profile role is set to "TECHNICIAN"

---

## Best Practices

1. **Always assign stores** to Store Managers and Technicians
2. **Use meaningful usernames** (e.g., tech_store1, manager_chennai)
3. **Keep passwords secure** - change default passwords
4. **Regular audit** of user access and permissions
5. **Limit Admin role** to actual system administrators only
6. **One profile per user** - never create duplicate profiles

---

## Quick Reference Commands

```bash
# Create superuser (for admin panel access)
python manage.py createsuperuser

# Create sample users with roles
python manage.py seed_users

# Run migrations after model changes
python manage.py makemigrations
python manage.py migrate

# Start development server
python manage.py runserver
```

---

## Login URL
`http://localhost:8000/login/`

## Admin Panel URL
`http://localhost:8000/admin/`

---

**Last Updated:** January 19, 2026
**System Version:** 1.0 with RBAC
