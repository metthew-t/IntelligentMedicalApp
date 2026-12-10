"""
Test notification system.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from apps.notifications.services import NotificationService, AppointmentReminderService
from apps.accounts.models import User
from apps.appointments.models import Appointment

print("=" * 60)
print("TESTING NOTIFICATION SYSTEM")
print("=" * 60)

# Test 1: Get a sample user
print("\n1. Getting sample user...")
user = User.objects.filter(patient_profile__isnull=False).first()
if user:
    print(f"   ✓ Found user: {user.get_full_name()} ({user.email})")
else:
    print("   ✗ No patient users found")
    exit(1)

# Test 2: Create notification preferences
print("\n2. Creating notification preferences...")
from apps.notifications.models import NotificationPreference
prefs, created = NotificationPreference.objects.get_or_create(
    user=user,
    defaults={
        'sms_enabled': True,
        'email_enabled': True,
        'appointment_reminders': True,
    }
)
print(f"   ✓ Preferences {'created' if created else 'found'}")

# Test 3: Send test SMS notification
print("\n3. Sending test SMS notification...")
notification = NotificationService.create_notification(
    recipient=user,
    channel='sms',
    message=f"Test SMS to {user.get_full_name()}",
    subject='Test Notification',
    priority='normal',
    category='appointment',
    send_immediately=True
)
if notification:
    print(f"   ✓ Notification created: {notification.id}")
    print(f"   Status: {notification.status}")
    print(f"   Provider: {notification.provider}")
else:
    print("   ✗ Notification not created (blocked by preferences)")

# Test 4: Send using template
print("\n4. Sending notification with template...")
notification2 = NotificationService.create_notification(
    recipient=user,
    channel='email',
    message='',  # Will be rendered from template
    template_code='welcome_patient',
    template_context={
        'patient_name': user.get_full_name(),
        'facility_name': 'Sample Hospital'
    },
    priority='normal',
    category='administrative',
    send_immediately=True
)
if notification2:
    print(f"   ✓ Notification created: {notification2.id}")
    print(f"   Subject: {notification2.subject}")
    print(f"   Message preview: {notification2.message[:100]}...")
else:
    print("   ✗ Notification not created")

# Test 5: Create in-app notification
print("\n5. Creating in-app notification...")
notification3 = NotificationService.create_notification(
    recipient=user,
    channel='in_app',
    message=f"Welcome to your patient portal, {user.get_full_name()}!",
    subject='Portal Welcome',
    priority='normal',
    category='administrative',
    action_url='/dashboard/',
    send_immediately=True
)
if notification3:
    print(f"   ✓ In-app notification created: {notification3.id}")
    print(f"   Can be fetched via API: /api/v1/notifications/notifications/unread/")
else:
    print("   ✗ Notification not created")

# Test 6: Test appointment reminders
print("\n6. Testing appointment reminder scheduling...")
upcoming_appointments = Appointment.objects.filter(
    status__in=['scheduled', 'confirmed']
).order_by('appointment_date', 'start_time')[:3]

if upcoming_appointments.exists():
    for apt in upcoming_appointments:
        print(f"\n   Processing appointment: {apt.id}")
        reminders = AppointmentReminderService.schedule_reminders_for_appointment(apt)
        print(f"   ✓ Scheduled {len(reminders)} reminders")
        for reminder in reminders:
            print(f"      - {reminder.channel} at {reminder.scheduled_at}")
else:
    print("   ! No upcoming appointments found to schedule reminders")

# Test 7: Statistics
print("\n7. Notification Statistics:")
from apps.notifications.models import Notification
from django.db.models import Count

stats = {
    'total': Notification.objects.count(),
    'by_channel': dict(Notification.objects.values('channel').annotate(count=Count('id')).values_list('channel', 'count')),
    'by_status': dict(Notification.objects.values('status').annotate(count=Count('id')).values_list('status', 'count')),
}

print(f"   Total notifications: {stats['total']}")
print(f"   By channel: {stats['by_channel']}")
print(f"   By status: {stats['by_status']}")

print("\n" + "=" * 60)
print("✅ NOTIFICATION SYSTEM TEST COMPLETE!")
print("=" * 60)
print("\nNext steps:")
print("1. Access admin: http://localhost:8000/admin/notifications/")
print("2. API endpoints:")
print("   - GET /api/v1/notifications/notifications/unread/")
print("   - POST /api/v1/notifications/notifications/ (create)")
print("   - GET /api/v1/notifications/messages/inbox/")
print("   - GET /api/v1/notifications/preferences/me/")
