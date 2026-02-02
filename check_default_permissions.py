import os
import sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'maxkb.settings')
sys.path.insert(0, '/opt/maxkb-app/apps')

import django
django.setup()

from common.constants.permission_constants import get_default_role_permission_mapping_list, RoleConstants

mappings = get_default_role_permission_mapping_list()
admin_mappings = [m for m in mappings if m.role_id == 'ADMIN']
appearance_mappings = [m for m in admin_mappings if 'APPEARANCE' in m.permission_id]
operation_mappings = [m for m in admin_mappings if 'OPERATION' in m.permission_id]

print('Total admin permissions:', len(admin_mappings))
print('APPEARANCE permissions:', appearance_mappings)
print('OPERATION permissions:', operation_mappings)
