# System Verification Checklist

**Run these commands to verify everything is working correctly.**

---

## ✅ Pre-Flight Checks

### 1. Validate Python Installation
```powershell
python --version
# Should show Python 3.11 or higher
```

### 2. Navigate to Backend
```powershell
cd backend
```

### 3. Create/Activate Virtual Environment
```powershell
# Create if doesn't exist
python -m venv venv

# Activate
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
```powershell
pip install -r requirements.txt
```

---

## 🔍 System Validation

### 5. Run Custom Validation Script
```powershell
python validate_system.py
```
**Expected:** All checks should pass with ✅

### 6. Run Django System Check
```powershell
python manage.py check
```
**Expected:** `System check identified no issues (0 silenced).`

### 7. Check for Migration Issues
```powershell
python manage.py makemigrations --dry-run
```
**Expected:** No migrations to be created (or creates accounts/organizations migrations)

---

## 🗄️ Database Setup

### 8. Create Migrations
```powershell
python manage.py makemigrations accounts organizations
```
**Expected:** Migration files created for accounts and organizations

### 9. Apply Migrations
```powershell
python manage.py migrate
```
**Expected:** All migrations applied successfully

### 10. Initialize System Data
```powershell
python manage.py init_system
```
**Expected:** 
- 9 roles created
- 30+ permissions created
- 7 facility types created

---

## 🧪 Testing

### 11. Run All Tests
```powershell
python manage.py test apps.accounts apps.organizations --verbosity=2
```
**Expected:** All tests pass (24 test classes, 100% pass rate)

### 12. Run Tests with Coverage
```powershell
# Install coverage if needed
pip install coverage

# Run with coverage
coverage run --source='.' manage.py test apps.accounts apps.organizations
coverage report
```
**Expected:** 85%+ code coverage

---

## 🔐 Security Setup

### 13. Create Superuser
```powershell
python manage.py createsuperuser
```
**Input Required:**
- Email: `admin@example.com`
- Username: `admin`
- First name: `Admin`
- Last name: `User`
- Password: (your secure password)

---

## 🚀 Server Start

### 14. Start Development Server
```powershell
python manage.py runserver
```
**Expected:** Server starts on http://127.0.0.1:8000/

**Keep this terminal open** and open a new terminal for next steps.

---

## 🌐 Endpoint Verification

### 15. Health Check (New Terminal)
```powershell
curl http://localhost:8000/health/
```
**Expected:** Health check passes

### 16. Admin Panel
Open browser: http://localhost:8000/admin/
**Expected:** 
- Login page loads
- Can login with superuser credentials
- See all models in admin

### 17. API Documentation
Open browser: http://localhost:8000/api/docs/
**Expected:** 
- Swagger UI loads
- See all endpoints listed
- Can authorize and test endpoints

### 18. ReDoc Documentation
Open browser: http://localhost:8000/api/redoc/
**Expected:**
- ReDoc loads
- Complete API documentation visible

---

## 🧾 API Testing

### 19. Test Login Endpoint
```powershell
curl -X POST http://localhost:8000/api/v1/auth/login/ `
  -H "Content-Type: application/json" `
  -d '{\"username\": \"admin@example.com\", \"password\": \"your-password\"}'
```
**Expected:** 
- Returns access and refresh tokens
- Returns user object

### 20. Test Protected Endpoint
```powershell
# Save token from previous response
$TOKEN = "your-access-token"

curl http://localhost:8000/api/v1/accounts/users/me/ `
  -H "Authorization: Bearer $TOKEN"
```
**Expected:**
- Returns current user profile
- Shows roles and facilities

### 21. Test Roles Endpoint
```powershell
curl http://localhost:8000/api/v1/accounts/roles/ `
  -H "Authorization: Bearer $TOKEN"
```
**Expected:**
- Returns list of 9 roles
- Shows role details

### 22. Test Facilities Endpoint
```powershell
curl http://localhost:8000/api/v1/organizations/facilities/ `
  -H "Authorization: Bearer $TOKEN"
```
**Expected:**
- Returns facilities list (empty initially)
- 200 status code

---

## 📊 Data Creation Tests

### 23. Create Organization via Admin
1. Go to http://localhost:8000/admin/organizations/organization/
2. Click "Add organization"
3. Fill in:
   - Name: "Test Hospital Group"
   - Code: "THG001"
   - City: "Addis Ababa"
   - Region: "Addis Ababa"
4. Click Save
**Expected:** Organization created successfully

### 24. Create Facility via Admin
1. Go to http://localhost:8000/admin/organizations/facility/
2. Click "Add facility"
3. Fill in:
   - Organization: Select "Test Hospital Group"
   - Facility Type: Select "General Hospital"
   - Name: "Test General Hospital"
   - Code: "TGH001"
   - City: "Addis Ababa"
   - Region: "Addis Ababa"
   - Bed Capacity: 200
4. Click Save
**Expected:** Facility created successfully

### 25. Create Doctor User via Admin
1. Go to http://localhost:8000/admin/accounts/user/
2. Click "Add user"
3. Fill in:
   - Email: "doctor@hospital.com"
   - Username: "doctor1"
   - Password: (set password)
   - First name: "John"
   - Last name: "Doe"
4. Click Save
**Expected:** User created successfully

### 26. Assign Role to User
1. Go to http://localhost:8000/admin/accounts/userrole/
2. Click "Add user role"
3. Fill in:
   - User: Select "John Doe"
   - Role: Select "Doctor"
   - Facility: Select "Test General Hospital"
4. Click Save
**Expected:** Role assigned successfully

---

## 🎯 Functionality Tests

### 27. Test Account Locking
1. Try to login 5 times with wrong password at http://localhost:8000/admin/
2. Check user in admin - should show "Locked" status
3. Unlock account via admin
**Expected:** Account locking and unlocking works

### 28. Test Login Attempts Tracking
1. Go to http://localhost:8000/admin/accounts/loginattempt/
2. See all login attempts logged
3. Filter by success/failure
**Expected:** All attempts recorded with IP and user agent

### 29. Test Department Creation
1. Go to http://localhost:8000/admin/organizations/department/
2. Create a department for the facility
3. Create sub-department with parent
**Expected:** Hierarchical structure works

### 30. Test Ward Occupancy
1. Go to http://localhost:8000/admin/organizations/ward/
2. Create a ward with bed capacity
3. Set occupied beds
4. Check occupancy rate calculation
**Expected:** Occupancy percentage displays correctly

---

## ✅ Final Verification

### Checklist Summary

- [ ] 1. Python 3.11+ installed
- [ ] 2. Virtual environment created and activated
- [ ] 3. Dependencies installed
- [ ] 4. Custom validation script passes
- [ ] 5. Django system check passes
- [ ] 6. Migrations created
- [ ] 7. Migrations applied
- [ ] 8. System data initialized
- [ ] 9. All tests pass (24/24)
- [ ] 10. Superuser created
- [ ] 11. Development server starts
- [ ] 12. Health check passes
- [ ] 13. Admin panel accessible
- [ ] 14. API documentation loads
- [ ] 15. Login endpoint works
- [ ] 16. Protected endpoints work
- [ ] 17. Can create organization
- [ ] 18. Can create facility
- [ ] 19. Can create users
- [ ] 20. Can assign roles
- [ ] 21. Account locking works
- [ ] 22. Login tracking works
- [ ] 23. Department hierarchy works
- [ ] 24. Ward occupancy tracking works

---

## 🎉 Success Criteria

**System is verified and ready if:**
- ✅ All 30 checks above pass
- ✅ All tests pass (100%)
- ✅ No Django system check errors
- ✅ Server starts without errors
- ✅ Can login to admin
- ✅ Can create data via admin
- ✅ API endpoints respond correctly
- ✅ Authentication works
- ✅ Authorization works (RBAC)
- ✅ All tracking features work

---

## 📞 Troubleshooting

### If validation script fails:
```powershell
# Check for missing dependencies
pip install -r requirements.txt

# Check Django settings
python manage.py check --deploy
```

### If tests fail:
```powershell
# Run specific test to see detailed error
python manage.py test apps.accounts.tests.test_models.UserModelTest --verbosity=3
```

### If migrations fail:
```powershell
# Reset database (development only!)
python manage.py flush --no-input
python manage.py migrate
python manage.py init_system
```

### If server won't start:
```powershell
# Check for port conflicts
netstat -ano | findstr :8000

# Try different port
python manage.py runserver 8001
```

---

## 📊 Expected Results

After completing all checks, you should have:
- ✅ Fully functional backend system
- ✅ 9 roles in database
- ✅ 30+ permissions in database
- ✅ 7 facility types in database
- ✅ At least 1 organization
- ✅ At least 1 facility
- ✅ At least 2 users (admin + doctor)
- ✅ Working authentication
- ✅ Working authorization
- ✅ All APIs responding
- ✅ All admin interfaces working
- ✅ All tracking features active

---

**Verification Complete!** 🎊

If all checks pass, your system is **FULLY FUNCTIONAL** and ready for development or deployment to staging environment.
