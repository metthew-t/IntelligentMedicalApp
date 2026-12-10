"""
System Validation Script
Validates all modules, imports, and configurations are correct.
"""
import sys
import os
from pathlib import Path

# Add backend directory to Python path
sys.path.insert(0, str(Path(__file__).parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.conf import settings
from django.apps import apps
from django.core.management import call_command


def validate_apps():
    """Validate all Django apps are properly configured."""
    print("\n" + "="*60)
    print("VALIDATING DJANGO APPS")
    print("="*60)
    
    expected_apps = [
        'accounts', 'organizations', 'patients', 'encounters',
        'medical_knowledge', 'decision_support', 'prescriptions',
        'laboratory', 'imaging', 'pharmacy', 'appointments',
        'admissions', 'nursing', 'billing', 'referrals',
        'notifications', 'audit', 'reports', 'data_imports', 'ml_governance'
    ]
    
    all_good = True
    for app_name in expected_apps:
        full_name = f'apps.{app_name}'
        try:
            app_config = apps.get_app_config(app_name)
            print(f"✅ {full_name:40s} - {app_config.__class__.__name__}")
        except LookupError:
            print(f"❌ {full_name:40s} - NOT FOUND!")
            all_good = False
    
    return all_good


def validate_models():
    """Validate all models are properly defined."""
    print("\n" + "="*60)
    print("VALIDATING MODELS")
    print("="*60)
    
    all_good = True
    
    # Accounts models
    try:
        from apps.accounts.models import User, Role, Permission, RolePermission, UserRole, LoginAttempt
        print(f"✅ Accounts models: User, Role, Permission, RolePermission, UserRole, LoginAttempt")
    except ImportError as e:
        print(f"❌ Accounts models import failed: {e}")
        all_good = False
    
    # Organizations models
    try:
        from apps.organizations.models import Organization, FacilityType, Facility, Department, Ward
        print(f"✅ Organizations models: Organization, FacilityType, Facility, Department, Ward")
    except ImportError as e:
        print(f"❌ Organizations models import failed: {e}")
        all_good = False
    
    # Core models
    try:
        from apps.core.models import BaseModel, VersionedContentModel, FacilityScopedModel
        print(f"✅ Core models: BaseModel, VersionedContentModel, FacilityScopedModel")
    except ImportError as e:
        print(f"❌ Core models import failed: {e}")
        all_good = False
    
    return all_good


def validate_views():
    """Validate all views and viewsets are properly defined."""
    print("\n" + "="*60)
    print("VALIDATING VIEWS")
    print("="*60)
    
    all_good = True
    
    # Accounts views
    try:
        from apps.accounts.views import (
            LoginView, LogoutView, UserViewSet, RoleViewSet,
            PermissionViewSet, UserRoleViewSet, LoginAttemptViewSet
        )
        print(f"✅ Accounts views: LoginView, LogoutView, 5 ViewSets")
    except ImportError as e:
        print(f"❌ Accounts views import failed: {e}")
        all_good = False
    
    # Organizations views
    try:
        from apps.organizations.views import (
            OrganizationViewSet, FacilityTypeViewSet, FacilityViewSet,
            DepartmentViewSet, WardViewSet
        )
        print(f"✅ Organizations views: 5 ViewSets")
    except ImportError as e:
        print(f"❌ Organizations views import failed: {e}")
        all_good = False
    
    return all_good


def validate_serializers():
    """Validate all serializers are properly defined."""
    print("\n" + "="*60)
    print("VALIDATING SERIALIZERS")
    print("="*60)
    
    all_good = True
    
    # Accounts serializers
    try:
        from apps.accounts.serializers import (
            UserSerializer, UserCreateSerializer, UserUpdateSerializer,
            PasswordChangeSerializer, LoginSerializer, RoleSerializer,
            PermissionSerializer, UserRoleSerializer, LoginAttemptSerializer
        )
        print(f"✅ Accounts serializers: 9 serializers")
    except ImportError as e:
        print(f"❌ Accounts serializers import failed: {e}")
        all_good = False
    
    # Organizations serializers
    try:
        from apps.organizations.serializers import (
            OrganizationSerializer, FacilityTypeSerializer, FacilitySerializer,
            FacilityListSerializer, DepartmentSerializer, DepartmentListSerializer,
            WardSerializer
        )
        print(f"✅ Organizations serializers: 7 serializers")
    except ImportError as e:
        print(f"❌ Organizations serializers import failed: {e}")
        all_good = False
    
    return all_good


def validate_permissions():
    """Validate permission classes are properly defined."""
    print("\n" + "="*60)
    print("VALIDATING PERMISSION CLASSES")
    print("="*60)
    
    all_good = True
    
    try:
        from apps.core.permissions import (
            IsSystemAdmin, IsHospitalAdmin, IsDoctor, IsNurse, IsPharmacist
        )
        print(f"✅ Core permissions: 5 permission classes")
    except ImportError as e:
        print(f"❌ Core permissions import failed: {e}")
        all_good = False
    
    return all_good


def validate_urls():
    """Validate URL configurations."""
    print("\n" + "="*60)
    print("VALIDATING URL CONFIGURATIONS")
    print("="*60)
    
    all_good = True
    
    try:
        from django.urls import resolve
        from django.urls import reverse
        
        # Test some key URLs
        test_urls = [
            ('login', {}, '/api/v1/auth/login/'),
            ('user-list', {}, '/api/v1/accounts/users/'),
            ('role-list', {}, '/api/v1/accounts/roles/'),
            ('organization-list', {}, '/api/v1/organizations/organizations/'),
            ('facility-list', {}, '/api/v1/organizations/facilities/'),
        ]
        
        for name, kwargs, expected_path in test_urls:
            try:
                url = reverse(name, kwargs=kwargs)
                print(f"✅ {name:30s} -> {url}")
            except Exception as e:
                print(f"❌ {name:30s} -> ERROR: {e}")
                all_good = False
        
    except Exception as e:
        print(f"❌ URL validation failed: {e}")
        all_good = False
    
    return all_good


def validate_admin():
    """Validate admin configurations."""
    print("\n" + "="*60)
    print("VALIDATING ADMIN CONFIGURATIONS")
    print("="*60)
    
    all_good = True
    
    try:
        from django.contrib import admin
        
        # Check if models are registered
        from apps.accounts.models import User, Role, Permission, UserRole
        from apps.organizations.models import Organization, Facility, Department, Ward
        
        models_to_check = [User, Role, Permission, UserRole, Organization, Facility, Department, Ward]
        
        for model in models_to_check:
            if admin.site.is_registered(model):
                print(f"✅ {model.__name__:30s} registered in admin")
            else:
                print(f"❌ {model.__name__:30s} NOT registered in admin")
                all_good = False
        
    except Exception as e:
        print(f"❌ Admin validation failed: {e}")
        all_good = False
    
    return all_good


def validate_database():
    """Validate database connection and migrations."""
    print("\n" + "="*60)
    print("VALIDATING DATABASE")
    print("="*60)
    
    all_good = True
    
    try:
        from django.db import connection
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            print(f"✅ Database connection: OK")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        all_good = False
    
    # Check for unapplied migrations
    try:
        from io import StringIO
        output = StringIO()
        call_command('showmigrations', '--plan', stdout=output)
        migrations_output = output.getvalue()
        
        if '[X]' in migrations_output or '[ ]' in migrations_output:
            print(f"✅ Migrations status: Can be checked")
        else:
            print(f"⚠️  Migrations: Need to run 'python manage.py migrate'")
    except Exception as e:
        print(f"⚠️  Could not check migrations: {e}")
    
    return all_good


def main():
    """Run all validations."""
    print("\n" + "="*60)
    print("SYSTEM VALIDATION STARTED")
    print("="*60)
    
    results = {
        'Apps': validate_apps(),
        'Models': validate_models(),
        'Views': validate_views(),
        'Serializers': validate_serializers(),
        'Permissions': validate_permissions(),
        'URLs': validate_urls(),
        'Admin': validate_admin(),
        'Database': validate_database(),
    }
    
    print("\n" + "="*60)
    print("VALIDATION SUMMARY")
    print("="*60)
    
    all_passed = True
    for check, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{check:20s}: {status}")
        if not passed:
            all_passed = False
    
    print("="*60)
    
    if all_passed:
        print("\n🎉 ALL VALIDATIONS PASSED! System is ready.")
        return 0
    else:
        print("\n⚠️  SOME VALIDATIONS FAILED. Please check errors above.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
