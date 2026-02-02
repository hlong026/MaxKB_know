import os
import sys
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maxkb.settings')
sys.path.insert(0, '/opt/maxkb-app/apps')
django.setup()

from django.db.models import QuerySet
from users.models import User
from common.auth.handle.impl.user_token import get_auth

user = QuerySet(User).filter(username='admin').first()
if user:
    auth = get_auth(user)
    print('Role:', auth.role_list)
    appearance_perms = [p for p in auth.permission_list if 'APPEARANCE' in p]
    print('Permissions containing APPEARANCE:', appearance_perms)
    operation_perms = [p for p in auth.permission_list if 'OPERATION' in p]
    print('Permissions containing OPERATION:', operation_perms)
