# EB Monitoring System - Role-Based Access Control (RBAC)

## Overview
This system implements a comprehensive role-based access control with three distinct user roles:
1. **Admin** - Full system access
2. **Store Manager** - Access to assigned stores with management capabilities
3. **Technician** - Can only enter readings for assigned stores

## User Roles & Permissions

### 1. Admin Role
**Access Level:** Full System Access

**Capabilities:**
- View all stores and data across the entire system
- Create, edit, and delete stores
- Create, edit, and delete EB readings for any store
- Manage tariff rates
- Access admin panel
- Manage users and assign roles
- View comprehensive dashboard with all data

**Use Case:**
System administrators who oversee the entire EB monitoring system and need complete control.

### 2. Store Manager Role
**Access Level:** Assigned Stores Only

**Capabilities:**
- View only assigned stores
- View EB readings for assigned stores
- Create new EB readings for assigned stores
- Edit existing EB readings for assigned stores
- Delete EB readings for assigned stores
- View dashboard filtered to assigned stores only
- Cannot create/edit/delete stores

**Use Case:**
Store managers who are responsible for specific retail locations and need to manage electricity data for their stores.

### 3. Technician Role
**Access Level:** Assigned Stores Only (Read-only except for creating readings)

**Capabilities:**
- View only assigned stores
- Create new EB readings for assigned stores
- View existing EB readings for assigned stores
- View dashboard filtered to assigned stores only
- **Cannot edit or delete** existing readings
- **Cannot create/edit/delete** stores

**Use Case:**
Field technicians who take meter readings at retail locations. They need to enter data but should not modify historical records.

## Data Filtering & Security

### Automatic Filtering
The system automatically filters all data based on user role:

1. **Dashboard:**
   - Admins see data from all stores
   - Managers/Technicians see only data from their assigned stores
   - KPI cards calculate based on accessible stores only
   - Charts and graphs reflect filtered data

2. **Store List:**
   - Users only see stores they have access to
   - Add/Edit/Delete buttons visible only to Admins

3. **Reading List:**
   - Users only see readings from accessible stores
   - Edit/Delete buttons visible only to Admins and Managers
   - Technicians see "View only" for existing readings

### Permission Checks
The system performs permission checks at multiple levels:

1. **View Level:**
   - `@login_required` decorator ensures user is authenticated
   - `@admin_required` decorator for admin-only views
   - `@manager_or_admin_required` decorator for manager/admin views

2. **Model Level:**
   - `can_access_store(store)` - Check if user can access specific store
   - `can_manage_stores()` - Check if user can CRUD stores
   - `can_manage_readings()` - Check if user can edit/delete readings
   - `can_enter_readings()` - Check if user can create readings

3. **Template Level:**
   - Conditional rendering based on `user.profile.role`
   - Action buttons shown/hidden based on permissions

## Setup & Configuration

### 1. Create Users in Django Admin

**Step 1:** Access the admin panel at `http://localhost:8000/admin/`

**Step 2:** Create a new user:
- Go to "Users" → "Add User"
- Set username and password
- Click "Save and continue editing"

**Step 3:** Assign Role & Stores:
- Scroll to "User Profile" section
- Select role from dropdown (Admin/Store Manager/Technician)
- For non-Admin roles, select assigned stores
- Add phone number (optional)
- Click "Save"

### 2. Using Sample Users

The system comes with pre-configured sample users:

```bash
# Run the seed_users command
python manage.py seed_users
```

**Sample Credentials:**

| Username     | Password   | Role           | Access        |
|--------------|------------|----------------|---------------|
| admin        | admin123   | Admin          | All stores    |
| manager1     | manager123 | Store Manager  | First 3 stores|
| technician1  | tech123    | Technician     | First store   |

### 3. Testing Role-Based Access

**Test Admin Access:**
1. Login as `admin/admin123`
2. Navigate to Stores → Should see all stores
3. Try to add a new store → Should be allowed
4. Navigate to Readings → Should see all readings
5. Try to edit/delete a reading → Should be allowed

**Test Store Manager Access:**
1. Login as `manager1/manager123`
2. Navigate to Stores → Should see only 3 assigned stores
3. Try to add a new store → Should get "Permission Denied" error
4. Navigate to Readings → Should see only readings from assigned stores
5. Try to create a reading for assigned store → Should be allowed
6. Try to edit/delete a reading → Should be allowed

**Test Technician Access:**
1. Login as `technician1/tech123`
2. Navigate to Stores → Should see only 1 assigned store
3. Try to add a new store → Should get "Permission Denied" error
4. Navigate to Readings → Should see only readings from assigned store
5. Try to create a new reading → Should be allowed
6. Try to edit/delete existing reading → Should get "Permission Denied" error

## Code Structure

### Models
**Location:** `stores/models.py`

```python
class UserProfile(models.Model):
    user = OneToOneField(User)
    role = CharField(choices=ROLE_CHOICES)
    assigned_stores = ManyToManyField('Store')
    
    # Helper methods
    def is_admin()
    def is_store_manager()
    def is_technician()
    def get_accessible_stores()
    def can_access_store(store)
    def can_manage_stores()
    def can_manage_readings()
```

### Views
**Location:** `stores/views.py`

All views implement role-based filtering:
```python
# Dashboard
@login_required
def dashboard(request):
    accessible_stores = request.user.profile.get_accessible_stores()
    # Filter all data by accessible_stores

# Store CRUD
@method_decorator(admin_required, name='dispatch')
class StoreCreateView(...)

# Reading CRUD
class EBReadingUpdateView(...):
    def dispatch(self, request, *args, **kwargs):
        if not request.user.profile.can_manage_readings():
            raise PermissionDenied(...)
```

### Services
**Location:** `stores/services.py`

All calculation services accept `accessible_stores` parameter:
```python
def get_monthly_data(accessible_stores=None):
    if accessible_stores:
        queryset = queryset.filter(store__in=accessible_stores)
```

### Decorators
**Location:** `stores/decorators.py`

```python
@admin_required           # Admin only
@manager_or_admin_required # Manager or Admin
@role_required('ADMIN', 'STORE_MANAGER') # Custom roles
```

### Middleware
**Location:** `stores/middleware.py`

```python
class RoleBasedAccessMiddleware:
    # Ensures users have profiles
    # Redirects appropriately
```

## Database Schema

### UserProfile Table
```sql
id: INTEGER PRIMARY KEY
user_id: INTEGER FOREIGN KEY (auth_user.id)
role: VARCHAR(20) ['ADMIN', 'STORE_MANAGER', 'TECHNICIAN']
phone_number: VARCHAR(15)
created_at: DATETIME
updated_at: DATETIME
```

### UserProfile_assigned_stores (Many-to-Many)
```sql
id: INTEGER PRIMARY KEY
userprofile_id: INTEGER FOREIGN KEY
store_id: INTEGER FOREIGN KEY
```

## API Endpoints (Future Enhancement)

If you plan to add REST API:

```
POST /api/auth/login/           # Authenticate user
POST /api/auth/logout/          # Logout user
GET  /api/stores/               # List accessible stores
GET  /api/readings/             # List accessible readings
POST /api/readings/             # Create reading (all roles)
PUT  /api/readings/{id}/        # Update reading (admin/manager)
DELETE /api/readings/{id}/      # Delete reading (admin/manager)
```

## Security Considerations

1. **Authentication Required:**
   - All views require login
   - Unauthenticated users redirected to login page

2. **Authorization Checks:**
   - Permission checks at view level
   - QuerySet filtering at database level
   - Template-level permission checks

3. **Data Isolation:**
   - Users cannot access other users' stores
   - URLs cannot be manipulated to access unauthorized data

4. **Admin Panel:**
   - Only admins can access Django admin
   - Store assignments managed through admin

## Troubleshooting

### Issue: User cannot login
**Solution:** 
- Ensure user has a UserProfile
- Check `user.profile` exists
- Verify password is correct

### Issue: Permission Denied errors
**Solution:**
- Check user role in admin panel
- Verify store assignments for non-admin users
- Check if user has `is_staff` for admin access

### Issue: User sees no stores/readings
**Solution:**
- For non-admin users, ensure stores are assigned in UserProfile
- Check `assigned_stores` field in admin
- Verify stores are marked as active

### Issue: Dashboard shows no data
**Solution:**
- Ensure EB readings exist for accessible stores
- Check date filters in dashboard
- Verify stores have readings for selected month

## Future Enhancements

1. **Additional Roles:**
   - Regional Manager (multiple store groups)
   - Auditor (read-only all stores)
   - Data Analyst (reports only)

2. **Fine-grained Permissions:**
   - Time-based access restrictions
   - Feature-level permissions
   - Report access control

3. **Activity Logging:**
   - Track user actions
   - Audit trail for changes
   - Security alerts

4. **Multi-tenant Support:**
   - Organization hierarchy
   - Department-level access
   - Cross-organization reporting

## Support

For issues or questions:
1. Check this documentation
2. Review code comments
3. Check Django logs
4. Contact system administrator

---

**Last Updated:** January 19, 2026
**Version:** 1.0
