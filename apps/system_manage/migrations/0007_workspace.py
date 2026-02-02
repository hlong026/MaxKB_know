# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: 0007_workspace.py
    @date: 2025/1/27
    @desc: 工作空间模型迁移
"""
from django.db import migrations, models
import django.db.models.deletion
import uuid_utils.compat


class Migration(migrations.Migration):

    dependencies = [
        ('users', '0001_initial'),
        ('system_manage', '0006_add_display_setting_type'),
    ]

    operations = [
        migrations.CreateModel(
            name='Workspace',
            fields=[
                ('id', models.UUIDField(default=uuid_utils.compat.uuid7, editable=False, primary_key=True, serialize=False, verbose_name='主键id')),
                ('name', models.CharField(max_length=128, verbose_name='工作空间名称')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, verbose_name='修改时间')),
            ],
            options={
                'db_table': 'workspace',
            },
        ),
        migrations.CreateModel(
            name='WorkspaceMember',
            fields=[
                ('id', models.UUIDField(default=uuid_utils.compat.uuid7, editable=False, primary_key=True, serialize=False, verbose_name='主键id')),
                ('role_id', models.CharField(default='member', max_length=128, verbose_name='角色ID')),
                ('role_name', models.CharField(default='成员', max_length=128, verbose_name='角色名称')),
                ('create_time', models.DateTimeField(auto_now_add=True, verbose_name='创建时间')),
                ('update_time', models.DateTimeField(auto_now=True, verbose_name='修改时间')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='users.user', verbose_name='用户')),
                ('workspace', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='system_manage.workspace', verbose_name='工作空间')),
            ],
            options={
                'db_table': 'workspace_member',
                'unique_together': {('workspace', 'user', 'role_id')},
            },
        ),
    ]
