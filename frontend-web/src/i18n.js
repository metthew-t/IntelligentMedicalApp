import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Translation resources
const resources = {
  en: {
    translation: {
      app: {
        name: 'Intelligent Medical System',
        welcome: 'Welcome to Intelligent Medical System',
      },
      auth: {
        login: 'Login',
        register: 'Register',
        email: 'Email',
        password: 'Password',
        confirmPassword: 'Confirm Password',
        forgotPassword: 'Forgot Password?',
        dontHaveAccount: "Don't have an account?",
        alreadyHaveAccount: 'Already have an account?',
        loginSuccess: 'Login successful!',
        registerSuccess: 'Registration successful!',
      },
      nav: {
        dashboard: 'Dashboard',
        patients: 'Patients',
        appointments: 'Appointments',
        prescriptions: 'Prescriptions',
        labResults: 'Lab Results',
        telemedicine: 'Telemedicine',
        chat: 'AI Assistant',
        settings: 'Settings',
        logout: 'Logout',
      },
      dashboard: {
        title: 'Dashboard',
        welcome: 'Welcome Back',
        totalPatients: 'Total Patients',
        todayAppointments: "Today's Appointments",
        pendingTests: 'Pending Tests',
        revenue: 'Monthly Revenue',
        appointmentTrends: 'Appointment Trends',
        departmentLoad: 'Department Load',
        recentActivity: 'Recent Activity',
      },
      appointment: {
        title: 'Appointments',
        bookAppointment: 'Book Appointment',
        selectDoctor: 'Select Doctor',
        selectDate: 'Select Date',
        selectTime: 'Select Time',
        reason: 'Reason for Visit',
        status: 'Status',
        upcoming: 'Upcoming',
        past: 'Past',
        cancelled: 'Cancelled',
        confirmed: 'Confirmed',
        pending: 'Pending',
      },
      chat: {
        title: 'AI Assistant',
        typeMessage: 'Type a message...',
        send: 'Send',
        typing: 'AI is typing...',
        greeting: 'Hello! How can I help you today?',
        quickActions: 'Quick Actions',
        bookAppointment: 'Book Appointment',
        checkStatus: 'Check Status',
        viewResults: 'View Results',
      },
      common: {
        save: 'Save',
        cancel: 'Cancel',
        delete: 'Delete',
        edit: 'Edit',
        view: 'View',
        search: 'Search',
        filter: 'Filter',
        loading: 'Loading...',
        noData: 'No data available',
        error: 'An error occurred',
        success: 'Success!',
      },
    },
  },
  am: {
    translation: {
      app: {
        name: 'ብልህ የህክምና ስርዓት',
        welcome: 'ወደ ብልህ የህክምና ስርዓት እንኳን ደህና መጡ',
      },
      auth: {
        login: 'ግባ',
        register: 'ይመዝገቡ',
        email: 'ኢሜይል',
        password: 'የይለፍ ቃል',
        confirmPassword: 'የይለፍ ቃል ያረጋግጡ',
        forgotPassword: 'የይለፍ ቃል ረሱ?',
        dontHaveAccount: 'መለያ የለዎትም?',
        alreadyHaveAccount: 'ቀድሞውኑ መለያ አለዎት?',
        loginSuccess: 'መግቢያ ተሳክቷል!',
        registerSuccess: 'ምዝገባ ተሳክቷል!',
      },
      nav: {
        dashboard: 'ዳሽቦርድ',
        patients: 'ታካሚዎች',
        appointments: 'ቀጠሮዎች',
        prescriptions: 'ማዘዣዎች',
        labResults: 'የላብራቶሪ ውጤቶች',
        telemedicine: 'ቴሌሜዲሲን',
        chat: 'AI ረዳት',
        settings: 'ቅንብሮች',
        logout: 'ውጣ',
      },
      dashboard: {
        title: 'ዳሽቦርድ',
        welcome: 'እንኳን ደህና መጡ',
        totalPatients: 'ጠቅላላ ታካሚዎች',
        todayAppointments: 'የዛሬ ቀጠሮዎች',
        pendingTests: 'በመጠበቅ ላይ ያሉ ምርመራዎች',
        revenue: 'የወር ገቢ',
        appointmentTrends: 'የቀጠሮ አዝማሚያዎች',
        departmentLoad: 'የመምሪያ ጫና',
        recentActivity: 'የቅርብ ጊዜ እንቅስቃሴ',
      },
      appointment: {
        title: 'ቀጠሮዎች',
        bookAppointment: 'ቀጠሮ ያስይዙ',
        selectDoctor: 'ሐኪም ይምረጡ',
        selectDate: 'ቀን ይምረጡ',
        selectTime: 'ሰዓት ይምረጡ',
        reason: 'የጉብኝት ምክንያት',
        status: 'ሁኔታ',
        upcoming: 'القادمة',
        past: 'ያለፈ',
        cancelled: 'ተሰርዟል',
        confirmed: 'ተረጋግጧል',
        pending: 'በመጠበቅ ላይ',
      },
      chat: {
        title: 'AI ረዳት',
        typeMessage: 'መልእክት ይተይቡ...',
        send: 'ላክ',
        typing: 'AI በመተየብ ላይ...',
        greeting: 'ሰላም! ዛሬ እንዴት ልርዳዎት እችላለሁ?',
        quickActions: 'ፈጣን እርምጃዎች',
        bookAppointment: 'ቀጠሮ ያስይዙ',
        checkStatus: 'ሁኔታ ይመልከቱ',
        viewResults: 'ውጤቶችን ይመልከቱ',
      },
      common: {
        save: 'አስቀምጥ',
        cancel: 'ሰርዝ',
        delete: 'ሰርዝ',
        edit: 'አርትዕ',
        view: 'እይ',
        search: 'ፈልግ',
        filter: 'አጣራ',
        loading: 'በመጫን ላይ...',
        noData: 'ምንም መረጃ የለም',
        error: 'ስህተት ተከስቷል',
        success: 'ተሳክቷል!',
      },
    },
  },
  om: {
    translation: {
      app: {
        name: 'Sirna Yaalaa Beektoo',
        welcome: 'Gara Sirna Yaalaa Beektoo Baga Nagaan Dhuftan',
      },
      auth: {
        login: 'Seeni',
        register: 'Galmaa\'i',
        email: 'Email',
        password: 'Jecha Icciitii',
        confirmPassword: 'Jecha Icciitii Mirkaneessi',
        forgotPassword: 'Jecha Icciitii Dagatte?',
      },
      nav: {
        dashboard: 'Dashboard',
        patients: 'Dhukkubsattoota',
        appointments: 'Beellaa',
        prescriptions: 'Qorichaa',
        labResults: "Bu'aa Labooratoorii",
        telemedicine: 'Telemedicine',
        chat: 'Gargaaraa AI',
        settings: 'Qindaa\'ina',
        logout: 'Ba\'i',
      },
      chat: {
        title: 'Gargaaraa AI',
        typeMessage: 'Ergaa barreessi...',
        send: 'Ergi',
        typing: 'AI barreessaa jira...',
        greeting: 'Akkam! Har\'a maal si gargaaruu danda\'a?',
      },
    },
  },
};

i18n
  .use(initReactI18next)
  .init({
    resources,
    lng: localStorage.getItem('language') || 'en',
    fallbackLng: 'en',
    interpolation: {
      escapeValue: false,
    },
  });

// Listen for language changes and update document direction
i18n.on('languageChanged', (lng) => {
  document.documentElement.dir = lng === 'ar' ? 'rtl' : 'ltr';
  document.documentElement.lang = lng;
  localStorage.setItem('language', lng);
});

export default i18n;
