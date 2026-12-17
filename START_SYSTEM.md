# 🚀 START YOUR MEDICAL SYSTEM - SIMPLE GUIDE

## ONE-TIME SETUP (Do this first time only)

### Step 1: Install Web App Dependencies
```bash
cd "c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM\frontend-web"
npm install
```

### Step 2: Create Environment File
Create file `frontend-web\.env` with this content:
```
VITE_API_URL=http://localhost:8000/api/v1
```

## STARTING THE SYSTEM (Every time you want to use it)

### Method 1: Manual Start (Recommended)

**Open 2 PowerShell terminals:**

**Terminal 1 - Backend:**
```bash
cd "c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM\backend"
py manage.py runserver
```

**Terminal 2 - Web App:**
```bash
cd "c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM\frontend-web"
npm run dev
```

**Wait 30 seconds, then open browser:**
- Web App: http://localhost:3000
- Admin Panel: http://localhost:8000/admin
- API Docs: http://localhost:8000/api/docs/

### Method 2: Use Start Script

Create file `start-system.ps1`:
```powershell
# Start Backend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM\backend'; py manage.py runserver"

# Wait for backend to start
Start-Sleep -Seconds 5

# Start Frontend
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd 'c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM\frontend-web'; npm run dev"

# Wait for frontend to start
Start-Sleep -Seconds 10

# Open browser
Start-Process "http://localhost:3000"
```

Run it:
```bash
powershell -ExecutionPolicy Bypass -File start-system.ps1
```

## FIRST TIME USE

1. **Backend should show:**
   ```
   Starting development server at http://127.0.0.1:8000/
   Quit the server with CTRL-BREAK.
   ```

2. **Web app should show:**
   ```
   VITE v5.0.8  ready in 1234 ms

   ➜  Local:   http://localhost:3000/
   ➜  Network: use --host to expose
   ➜  press h to show help
   ```

3. **Browser opens automatically to: http://localhost:3000**

4. **Register your first user:**
   - Click "Register"
   - Enter your details
   - Choose language (English, አማርኛ, Oromoo, etc.)
   - Submit

5. **Login and explore:**
   - Dashboard - See statistics
   - Patients - Manage patients
   - Appointments - Book appointments
   - Chat - Talk to AI in 6 languages!

## QUICK TESTS

### Test 1: AI Chatbot
1. Go to "AI Assistant" page
2. Type: "hello"
3. AI responds: "Hello! How can I help you today?"
4. Try in Amharic: "ሰላም"
5. AI responds in Amharic!

### Test 2: Book Appointment
1. Go to "Appointments"
2. Click "Book Appointment"
3. Select doctor
4. Choose date/time
5. Submit
6. See appointment in dashboard!

### Test 3: Change Language
1. Click language selector (top right)
2. Select "አማርኛ" (Amharic)
3. Entire interface changes to Amharic!
4. Try other languages

## USING ON YOUR PHONE

### Option 1: Web Browser (Easiest)
1. Find your computer's IP:
   ```bash
   ipconfig
   ```
   Look for "IPv4 Address" (e.g., 192.168.1.5)

2. On your phone browser, go to:
   ```
   http://YOUR_IP:3000
   ```
   Example: http://192.168.1.5:3000

3. **Important:** Phone and computer must be on same WiFi!

### Option 2: Native Mobile App (Better Experience)

1. **Install Expo Go on your phone:**
   - Android: Play Store → "Expo Go"
   - iOS: App Store → "Expo Go"

2. **Create mobile app:**
   ```bash
   cd "c:\Users\Pc\Downloads\INTELLIGENT MEDICAL AND HOSPITAL MANAGEMENT SYSTEM"
   npx create-expo-app frontend-mobile
   ```

3. **Start mobile app:**
   ```bash
   cd frontend-mobile
   npx expo start
   ```

4. **Scan QR code with Expo Go app**

5. **App opens on your phone!**

## STOPPING THE SYSTEM

Press `Ctrl+C` in both terminals (backend and frontend)

Or close the terminal windows.

## COMMON ISSUES

**Problem: "Port 8000 is already in use"**
```bash
# Something else using port 8000
# Stop other Django servers or change port:
py manage.py runserver 8001
```

**Problem: "Port 3000 is already in use"**
```bash
# Stop other web apps or Vite will suggest port 3001
# Or manually change in vite.config.js
```

**Problem: "npm: command not found"**
```bash
# Node.js not installed
# Download from: https://nodejs.org/
# Install and restart terminal
```

**Problem: Web page shows blank**
```bash
# Clear cache:
Ctrl+Shift+R (Chrome/Edge)
Cmd+Shift+R (Mac)

# Or open in incognito/private mode
```

**Problem: Cannot connect to backend**
```bash
# Check backend is running:
# Should see "Starting development server" message

# Check .env file exists:
dir frontend-web\.env

# Check .env content:
cat frontend-web\.env
```

## FEATURES TO TRY

✅ **Dashboard** - View statistics and charts  
✅ **Patients** - Add, edit, delete patients  
✅ **Appointments** - Book and manage appointments  
✅ **AI Chat** - Chat in 6 languages  
✅ **Prescriptions** - Manage medications  
✅ **Lab Results** - View test results  
✅ **Language Switch** - Try all 6 languages  
✅ **Admin Panel** - Manage everything  

## ADMIN ACCESS

1. Create superuser (first time only):
   ```bash
   cd backend
   py manage.py createsuperuser
   ```

2. Access admin:
   ```
   http://localhost:8000/admin
   ```

3. Login with superuser credentials

4. Manage:
   - Users
   - Patients
   - Appointments
   - AI Intents
   - Translations
   - Everything!

## API DOCUMENTATION

**Interactive API Docs:**
- Swagger: http://localhost:8000/api/docs/
- ReDoc: http://localhost:8000/api/redoc/

**Try API directly:**
1. Go to http://localhost:8000/api/docs/
2. Click "Authorize"
3. Login to get token
4. Try any endpoint!

## URLS TO BOOKMARK

📱 **Web App:** http://localhost:3000  
⚙️ **Backend:** http://localhost:8000  
👨‍💼 **Admin:** http://localhost:8000/admin  
📚 **API Docs:** http://localhost:8000/api/docs/  
📖 **ReDoc:** http://localhost:8000/api/redoc/  

## PRODUCTION DEPLOYMENT

When ready to deploy:

1. **Backend:** Deploy to Heroku, DigitalOcean, or AWS
2. **Web App:** Deploy to Vercel or Netlify (free)
3. **Mobile App:** Build APK/IPA with EAS

See `FRONTEND_COMPLETE_GUIDE.md` for detailed deployment instructions.

## NEED HELP?

1. Check `FRONTEND_COMPLETE_GUIDE.md`
2. Check `AI_ASSISTANT_IMPLEMENTATION.md`
3. Check API docs at http://localhost:8000/api/docs/
4. All code is documented with comments

## 🎉 YOU'RE READY TO GO!

**Simple 3-step start:**
1. Terminal 1: `cd backend && py manage.py runserver`
2. Terminal 2: `cd frontend-web && npm run dev`
3. Browser: http://localhost:3000

**That's it! Your complete medical system is running!** 🚀

---

**Pro tip:** Create desktop shortcuts to:
- http://localhost:3000 (Web App)
- http://localhost:8000/admin (Admin)
- http://localhost:8000/api/docs/ (API Docs)
