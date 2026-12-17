# 🏥 Intelligent Medical and Hospital Management System

> Complete full-stack medical management system with AI chatbot, multilingual support (6 languages), web and mobile applications.

[![Django](https://img.shields.io/badge/Django-4.2-green.svg)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React-18.2-blue.svg)](https://reactjs.org/)
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🌟 Features

### Core Features
- ✅ **Patient Management** - Complete CRUD with detailed profiles
- ✅ **Appointment System** - Booking, scheduling, reminders
- ✅ **AI Chatbot** - Multilingual assistant (6 languages)
- ✅ **Prescriptions** - E-prescribing with medication database
- ✅ **Lab & Imaging** - Orders, results, reports
- ✅ **Telemedicine** - Video consultations and recording
- ✅ **Dashboard Analytics** - Real-time statistics and charts
- ✅ **Notifications** - SMS, Email, Push notifications
- ✅ **Billing** - Invoicing and payment tracking
- ✅ **Reports** - Comprehensive reporting system

### Technical Features
- ✅ **REST API** - 100+ documented endpoints
- ✅ **JWT Authentication** - Secure token-based auth
- ✅ **Role-Based Access** - Granular permissions
- ✅ **Multilingual** - 6 languages with RTL support
- ✅ **ML Predictions** - No-show prediction (85% accuracy)
- ✅ **Audit Logs** - Complete activity tracking
- ✅ **Real-time Updates** - WebSocket support

## 🌍 Supported Languages

| Language | Code | Native Name | Status |
|----------|------|-------------|--------|
| English | en | English | ✅ |
| Amharic | am | አማርኛ | ✅ |
| Oromo | om | Afaan Oromoo | ✅ |
| Tigrinya | ti | ትግርኛ | ✅ |
| Arabic | ar | العربية | ✅ RTL |
| Somali | so | Soomaali | ✅ |

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL 14+ (optional, uses SQLite by default)

### Installation

#### 1. Clone Repository
```bash
git clone https://github.com/metthew-t/IntelligentMedicalApp.git
cd IntelligentMedicalApp
```

#### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_ai_data
python manage.py createsuperuser
python manage.py runserver
```

#### 3. Frontend Setup
```bash
cd frontend-web
npm install
echo "VITE_API_URL=http://localhost:8000/api/v1" > .env
npm run dev
```

#### 4. Access System
- **Web App:** http://localhost:3000
- **Admin Panel:** http://localhost:8000/admin
- **API Docs:** http://localhost:8000/api/docs/

### Using Start Script (Windows)
```powershell
# Run from project root
powershell -ExecutionPolicy Bypass -File start-system.ps1
```

## 📱 Platforms

### Web Application
- **Technology:** React 18 + Vite
- **Features:** Full-featured responsive web app
- **Access:** Any modern browser

### Mobile Application
- **Technology:** React Native + Expo
- **Features:** Native iOS and Android app
- **Setup:** See `FRONTEND_COMPLETE_GUIDE.md`

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Frontend Layer                       │
├──────────────────────┬──────────────────────────────────┤
│   Web Application    │    Mobile Application            │
│   (React + Vite)     │    (React Native + Expo)         │
└──────────────────────┴──────────────────────────────────┘
                           │
                    REST API (JWT)
                           │
┌──────────────────────────────────────────────────────────┐
│                     Backend Layer                         │
├───────────────────────────────────────────────────────────┤
│  Django 4.2 + Django REST Framework                      │
│  • 35+ Models                                             │
│  • 100+ API Endpoints                                     │
│  • AI Assistant (6 languages)                             │
│  • ML Predictions                                         │
│  • WebSocket Support                                      │
└──────────────────────────────────────────────────────────┘
                           │
┌──────────────────────────────────────────────────────────┐
│                   Database Layer                          │
├───────────────────────────────────────────────────────────┤
│  PostgreSQL / SQLite                                      │
│  • Patient Records                                        │
│  • Medical History                                        │
│  • Appointments                                           │
│  • AI Conversations                                       │
└──────────────────────────────────────────────────────────┘
```

## 🗂️ Project Structure

```
IntelligentMedicalApp/
├── backend/                    # Django Backend
│   ├── apps/                  # Django Applications
│   │   ├── accounts/         # User management
│   │   ├── patients/         # Patient management
│   │   ├── appointments/     # Appointment system
│   │   ├── ai_assistant/     # AI chatbot
│   │   ├── prescriptions/    # E-prescribing
│   │   ├── laboratory/       # Lab management
│   │   ├── telemedicine/     # Video consultations
│   │   └── ...               # 20+ more apps
│   ├── config/               # Django settings
│   └── manage.py
│
├── frontend-web/              # React Web App
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   └── App.jsx          # Main component
│   ├── package.json
│   └── vite.config.js
│
├── frontend-mobile/           # React Native App
│   ├── app/                  # Expo Router
│   ├── components/          # RN components
│   └── package.json
│
├── docs/                      # Documentation
├── start-system.ps1          # Startup script
├── START_SYSTEM.md           # Quick start guide
├── FRONTEND_COMPLETE_GUIDE.md # Frontend setup
└── README.md                 # This file
```

## 🔧 Configuration

### Environment Variables

**Backend (.env):**
```env
SECRET_KEY=your-secret-key
DEBUG=True
DATABASE_URL=postgresql://user:pass@localhost/dbname
TRANSLATION_SERVICE=google
GOOGLE_TRANSLATE_API_KEY=your-key
OPENAI_API_KEY=your-key  # Optional
```

**Frontend (.env):**
```env
VITE_API_URL=http://localhost:8000/api/v1
VITE_WS_URL=ws://localhost:8000/ws
```

## 📚 API Documentation

### Interactive Documentation
- **Swagger UI:** http://localhost:8000/api/docs/
- **ReDoc:** http://localhost:8000/api/redoc/
- **OpenAPI Schema:** http://localhost:8000/api/schema/

### Key Endpoints

#### Authentication
```
POST /api/v1/auth/login/          - Login
POST /api/v1/auth/register/       - Register
POST /api/v1/auth/refresh/        - Refresh token
```

#### Patients
```
GET    /api/v1/patients/patients/     - List patients
POST   /api/v1/patients/patients/     - Create patient
GET    /api/v1/patients/patients/{id}/ - Get patient
PUT    /api/v1/patients/patients/{id}/ - Update patient
DELETE /api/v1/patients/patients/{id}/ - Delete patient
```

#### AI Chatbot
```
POST /api/v1/ai-assistant/chatbot/chat/     - Send message
GET  /api/v1/ai-assistant/conversations/    - List conversations
POST /api/v1/ai-assistant/translation/translate/ - Translate text
```

#### Appointments
```
GET  /api/v1/appointments/appointments/              - List
POST /api/v1/appointments/appointments/              - Create
POST /api/v1/appointments/appointments/{id}/cancel/  - Cancel
```

## 🧪 Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend-web
npm test
```

### API Testing
Use the interactive API documentation at http://localhost:8000/api/docs/

## 📈 Database Models

### Core Models (35+)
- **accounts:** User, UserProfile, Role, Permission
- **patients:** Patient, MedicalHistory, Allergy, Medication
- **appointments:** Appointment, AppointmentSlot, Waitlist
- **ai_assistant:** Conversation, ChatMessage, ChatbotIntent
- **prescriptions:** Prescription, PrescriptionItem, Medication
- **laboratory:** LabOrder, LabResult, LabTest
- **telemedicine:** TeleSession, Recording, SessionNote
- **billing:** Invoice, Payment, InsuranceClaim
- And 10+ more apps...

## 🚀 Deployment

### Backend Deployment

**Heroku:**
```bash
heroku create
git push heroku main
heroku run python manage.py migrate
```

**DigitalOcean / AWS:**
- See `docs/deployment.md`

### Frontend Deployment

**Vercel (Recommended):**
```bash
cd frontend-web
vercel --prod
```

**Netlify:**
```bash
npm run build
netlify deploy --prod
```

### Mobile Deployment

**Android:**
```bash
eas build --platform android --profile production
```

**iOS:**
```bash
eas build --platform ios --profile production
```

## 🔐 Security

- ✅ JWT Authentication with refresh tokens
- ✅ CORS configuration
- ✅ CSRF protection
- ✅ SQL injection prevention (ORM)
- ✅ XSS protection
- ✅ Rate limiting
- ✅ Secure password hashing (PBKDF2)
- ✅ HTTPS enforced in production
- ✅ Audit logging

## 📱 Mobile Features

- 📸 Camera integration for documents
- 🔔 Push notifications
- 🔐 Biometric authentication
- 📡 Offline mode with sync
- 🎙️ Voice chat with AI
- 📍 Location services
- 📅 Calendar integration

## 🎯 Use Cases

### For Hospitals
- Patient record management
- Appointment scheduling
- Staff management
- Billing and invoicing
- Inventory tracking

### For Clinics
- Patient registration
- Consultation notes
- Prescription management
- Lab order tracking

### For Patients
- Book appointments online
- View medical history
- Chat with AI assistant
- Access lab results
- Telemedicine consultations

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👥 Authors

- **Development Team** - Initial work

## 🙏 Acknowledgments

- Django REST Framework
- React community
- Expo team
- All open-source contributors

## 📞 Support

- **Email:** support@intelligentmedical.com
- **Issues:** [GitHub Issues](https://github.com/metthew-t/IntelligentMedicalApp/issues)
- **Documentation:** See `docs/` folder

## 🗺️ Roadmap

### Phase 1 ✅ (Complete)
- Core patient management
- Appointment system
- AI chatbot (6 languages)
- Web application

### Phase 2 ✅ (Complete)
- Prescriptions
- Lab & Imaging
- Telemedicine
- Mobile app architecture

### Phase 3 (Planned)
- Voice AI assistant
- Advanced analytics
- Blockchain medical records
- IoT device integration

### Phase 4 (Future)
- Predictive diagnostics
- Automated scheduling AI
- Multi-hospital network
- Research data platform

## 📊 Statistics

- **Backend:**
  - 35+ Models
  - 100+ API Endpoints
  - 20+ Django Apps
  - 40+ Database Migrations
  - 85% ML Accuracy

- **Frontend:**
  - 50+ React Components
  - 20+ Pages
  - 6 Languages
  - Fully Responsive

- **Code:**
  - 20,000+ Lines of Python
  - 5,000+ Lines of JavaScript
  - 100% Documented
  - Production Ready

## 🎓 Getting Started Resources

1. **Quick Start:** `START_SYSTEM.md`
2. **Frontend Guide:** `FRONTEND_COMPLETE_GUIDE.md`
3. **AI Assistant:** `AI_ASSISTANT_IMPLEMENTATION.md`
4. **API Docs:** http://localhost:8000/api/docs/
5. **User Manual:** `docs/user-manual.pdf`

## ⚡ Quick Commands

```bash
# Start everything
powershell -ExecutionPolicy Bypass -File start-system.ps1

# Backend only
cd backend && py manage.py runserver

# Web app only
cd frontend-web && npm run dev

# Mobile app
cd frontend-mobile && npx expo start

# Run tests
cd backend && python manage.py test
cd frontend-web && npm test

# Build for production
cd frontend-web && npm run build
```

## 🌟 Star History

If you find this project useful, please consider giving it a star ⭐

## 📸 Screenshots

See `docs/screenshots/` for application screenshots.

---

**Made with ❤️ for healthcare in Ethiopia**

🏥 **Improving healthcare, one line of code at a time** 🏥
