# EB Monitoring System - Quick Start Guide with RBAC

## 🚀 Quick Start

### 1. Activate Virtual Environment & Start Server
```bash
cd /Users/jerish/Desktop/EB_System
source env/bin/activate
python manage.py runserver
```

### 2. Access the Application
Open your browser and go to: **http://localhost:8000**

You will be redirected to the login page.

---

## 👥 Sample User Accounts

### Admin Account
- **Username:** `admin`
- **Password:** `admin123`
- **Access:** All stores, full system control
- **Can:** Create/edit/delete stores, manage all readings, access admin panel

### Store Manager Account
- **Username:** `manager1`
- **Password:** `manager123`
- **Access:** First 3 stores only
- **Can:** View assigned stores, create/edit/delete readings for assigned stores
- **Cannot:** Create or modify stores

### Technician Account
- **Username:** `technician1`
- **Password:** `tech123`
- **Access:** First store only
- **Can:** View assigned store, create new readings
- **Cannot:** Edit/delete readings, create or modify stores

---

## 🎯 Testing Different Roles

### Test Scenario 1: Admin Access
```
1. Login as: admin/admin123
2. Go to Dashboard → See all stores data
3. Go to Stores → Click "Add New Store"
4. Create a test store → ✅ Success
5. Go to Readings → Click Edit on any reading
6. Modify and save → ✅ Success
```

### Test Scenario 2: Store Manager Access
```
1. Login as: manager1/manager123
2. Go to Dashboard → See only 3 stores data
3. Go to Stores → No "Add New Store" button
4. Try to access /stores/create/ directly → ❌ Permission Denied
5. Go to Readings → Click "Add New Reading"
6. Create reading for assigned store → ✅ Success
7. Edit existing reading → ✅ Success
```

### Test Scenario 3: Technician Access
```
1. Login as: technician1/tech123
2. Go to Dashboard → See only 1 store data
3. Go to Stores → No "Add New Store" button
4. Go to Readings → Click "Add New Reading"
5. Create new reading → ✅ Success
6. Try to edit existing reading → ❌ Permission Denied
7. Edit/Delete buttons show "View only"
```

---

## 🛠️ Managing Users & Roles

### Access Django Admin Panel
```
URL: http://localhost:8000/admin/
Login with admin credentials (admin/admin123)
```

### Create New User with Role

**Step 1: Create User**
1. Go to "Users" → Click "Add User"
2. Enter username and password
3. Click "Save and continue editing"

**Step 2: Assign Role & Stores**
1. Scroll to "User Profile" section
2. Select role:
   - **Admin** - Full access (no store assignment needed)
   - **Store Manager** - Can manage assigned stores
   - **Technician** - Can only enter readings
3. Select assigned stores (use Ctrl/Cmd to select multiple)
4. Add contact phone number (optional)
5. Click "Save"

### Modify User Access
1. Go to "Users" → Click on username
2. Scroll to "User Profile" section
3. Change role or assigned stores
4. Click "Save"

---

## 📊 Dashboard Features by Role

### Admin Dashboard
- ✅ View all stores KPIs
- ✅ Filter by any store
- ✅ See system-wide statistics
- ✅ Access all charts and reports
- ✅ No restrictions

### Manager Dashboard
- ✅ View assigned stores KPIs only
- ✅ Filter by assigned stores only
- ⚠️ Cannot select unassigned stores
- ✅ See statistics for accessible stores
- ⚠️ Limited to assigned data

### Technician Dashboard
- ✅ View assigned stores KPIs only
- ✅ Filter by assigned stores only
- ⚠️ Cannot select unassigned stores
- ✅ See basic statistics
- ⚠️ Limited to assigned data

---

## 🔒 Permission Matrix

| Feature | Admin | Store Manager | Technician |
|---------|-------|---------------|------------|
| **Dashboard** |
| View all stores | ✅ | ❌ | ❌ |
| View assigned stores | ✅ | ✅ | ✅ |
| **Stores** |
| View stores | All | Assigned | Assigned |
| Create stores | ✅ | ❌ | ❌ |
| Edit stores | ✅ | ❌ | ❌ |
| Delete stores | ✅ | ❌ | ❌ |
| **EB Readings** |
| View readings | All | Assigned | Assigned |
| Create readings | ✅ | ✅ | ✅ |
| Edit readings | ✅ | ✅ | ❌ |
| Delete readings | ✅ | ✅ | ❌ |
| **Tariff Rates** |
| View tariffs | ✅ | ✅ | ✅ |
| Manage tariffs | ✅ | ❌ | ❌ |
| **Admin Panel** |
| Access admin | ✅ | ❌ | ❌ |
| Manage users | ✅ | ❌ | ❌ |

---

## 🎨 Visual Indicators

### Role Badges in UI
- **Admin** - Red badge (`🔴 Admin`)
- **Store Manager** - Blue badge (`🔵 Store Manager`)
- **Technician** - Green badge (`🟢 Technician`)

### Navigation Indicators
- Sidebar shows "Your Access" with:
  - Admin: "🛡️ Full Access"
  - Manager: "🏪 X Store(s)"
  - Technician: "🔧 X Store(s)"

---

## 🐛 Troubleshooting

### Problem: Cannot login
**Solution:** 
- Verify credentials are correct
- Check if user has UserProfile (visible in admin)
- Try resetting password in admin panel

### Problem: See "Permission Denied" page
**Solution:**
- Check your role in navbar dropdown
- Verify you have assigned stores (for non-admin)
- Contact admin to update permissions

### Problem: Dashboard shows no data
**Solution:**
- Check if you have assigned stores
- Verify stores have EB readings
- Try different month/year filter

### Problem: Cannot edit readings
**Solution:**
- Technicians cannot edit readings (by design)
- Only Admin and Managers can edit
- Contact manager or admin if needed

---

## 📝 Common Tasks

### Task: Add EB Reading (All Roles)
```
1. Login to system
2. Go to "EB Readings" in sidebar
3. Click "Add New Reading"
4. Select store (only your assigned stores shown)
5. Enter date and units (Normal, Peak, Non-Peak)
6. Add notes (optional)
7. Click "Save"
8. Cost is calculated automatically
```

### Task: View Monthly Report (All Roles)
```
1. Login to system
2. Go to "Dashboard"
3. Select Month and Year from filters
4. Select specific store (optional)
5. View KPI cards and charts
6. Data filtered based on your role
```

### Task: Assign Stores to User (Admin Only)
```
1. Login as admin
2. Go to Admin Panel (http://localhost:8000/admin/)
3. Click "Users"
4. Find and click on user
5. Scroll to "User Profile" section
6. In "Assigned stores" field, select stores
7. Click "Save"
8. User can now access those stores
```

---

## 🔄 Workflow Examples

### Workflow 1: Daily Reading Entry (Technician)
```
Morning (8:00 AM):
1. Technician visits store
2. Takes meter readings
3. Logs into EB system
4. Goes to "EB Readings" → "Add New Reading"
5. Selects assigned store
6. Enters today's date
7. Fills in Normal, Peak, Non-Peak units
8. Adds notes: "All meters working properly"
9. Clicks "Save"
10. System calculates cost automatically
```

### Workflow 2: Monthly Review (Manager)
```
1st of each month:
1. Manager logs in
2. Goes to Dashboard
3. Selects previous month
4. Reviews KPIs for all assigned stores
5. Checks for any anomalies
6. Goes to "EB Readings" list
7. Reviews individual readings
8. If needed, edits incorrect readings
9. Generates report (exports data if needed)
10. Reports to Admin/Regional Manager
```

### Workflow 3: System Management (Admin)
```
Weekly tasks:
1. Admin logs in
2. Reviews all stores dashboard
3. Checks for missing readings
4. Verifies new store setup
5. Goes to Admin Panel
6. Reviews user accounts
7. Adjusts permissions if needed
8. Updates tariff rates (if changed)
9. Monitors system health
10. Responds to support requests
```

---

## 📞 Support & Help

### Need Help?
1. Check this guide first
2. Review RBAC_DOCUMENTATION.md for detailed info
3. Check Django logs for errors
4. Contact system administrator

### Report Issues
- Permission problems → Contact Admin
- Technical errors → Check terminal/logs
- Missing features → Submit feature request

---

## 🎓 Training Resources

### For Technicians
- Focus on: Login, Dashboard basics, Adding readings
- Time needed: 15 minutes
- Practice with test data

### For Store Managers
- Focus on: All technician tasks + Editing readings, Monthly reviews
- Time needed: 30 minutes
- Practice with sample scenarios

### For Admins
- Focus on: All features, User management, System configuration
- Time needed: 60 minutes
- Review full documentation

---

**System Version:** 1.0  
**Last Updated:** January 19, 2026  
**For questions:** Contact System Administrator
