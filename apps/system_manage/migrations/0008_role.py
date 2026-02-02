# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: 0008_role.py
    @date: 2025/1/27
    @desc: 角色管理模型迁移
"""
from django.db import migrations, models
import django.db.models.deletion
import uuid_utils.compat


def create_default_roles(apps, schema_editor):
    """创建默认内置角色"""
    Role = apps.get_model('system_manage', 'Role')
    
    # 创建内置角色
    Role.objects.get_or_create(
        role_name='系统管理员',
        defaults={
            'type': 'ADMIN',
            'internal': True,
            'create_user': 'system'
        }
    )
    Role.objects.get_or_create(
        role_name='普通用户',
        defaults={
            'type': 'USER',
            'internal': True,
            'create_user': 'system'
        }
    )
    Role.objects.get_or_create(
        role_name='工作空间管理员',
        defaults={
            'type': 'WORKSPACE_MANAGE',
            'internal': True,
            'create_user': 'system'
        }
    )


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),
        ('system_manage', '0007_workspace'),
    ]

    operations = [
        migrations.CreateModel(
            name='Role',
            fields=[
                ('id', models.UUIDField(default=uuid_utils.compat.uuid7, editable=False, primary_key=True, serialize=False, verbose_name='主键id')),
                ('role_name', models.CharField(max_length=128, verbose_name='角色名称')),
                ('type', models.CharField(choices=[('ADMIN', '系统管理员'), ('USER', '普通用户'), ('WORKSPACE_MANAGE', '工作空间管理员')], default='USER', max_length=32, verbose_name='角色类型')),
                ('internal', models.BooleanField(default=False, verbose_name='是否内置角色')),
                ('create_user', models.CharField(blank=True, max_length=128, null=True, verbose_name='创建人')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, verbose_name='修改时间')),
            ],
            options={
                'db_table': 'role',
            },
        ),
        migrations.CreateModel(
            name='RolePermission',
            fields=[
                ('id', models.UUIDField(default=uuid_utils.compat.uuid7, editable=False, primary_key=True, serialize=False, verbose_name='主键id')),
                ('permission_id', models.CharField(max_length=128, verbose_name='权限ID')),
                ('enable', models.BooleanField(default=True, verbose_name='是否启用')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, verbose_name='修改时间')),
                ('role', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='system_manage.role', verbose_name='角色')),
            ],
            options={
                'db_table': 'role_permission',
                'unique_together': {('role', 'permission_id')},
            },
        ),
        migrations.CreateModel(
            name='RoleMember',
            fields=[
                ('id', models.UUIDField(default=uuid_utils.compat.uuid7, editable=False, primary_key=True, serialize=False, verbose_name='主键id')),
                ('workspace_id', models.CharField(default='default', max_length=128, verbose_name='工作空间ID')),
                ('workspace_name', models.CharField(default='默认工作空间', max_length=128, verbose_name='工作空间名称')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, verbose_name='修改时间')),
                ('role', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='system_manage.role', verbose_name='角色')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='users.user', verbose_name='用户')),
            ],
            options={
                'db_table': 'role_member',
                'unique_together': {('role', 'user', 'workspace_id')},
            },
        ),
        migrations.RunPython(create_default_roles),
    ]
