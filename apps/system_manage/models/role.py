# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: role.py
    @date: 2025/1/27
    @desc: 角色管理模型
"""
import uuid_utils.compat as uuid
from django.contrib.postgres.fields import ArrayField
from django.db import models

from users.models import User


class RoleType(models.TextChoices):
    """角色类型"""
    ADMIN = 'ADMIN', '系统管理员'
    USER = 'USER', '普通用户'
    WORKSPACE_MANAGE = 'WORKSPACE_MANAGE', '工作空间管理员'


class Role(models.Model):
    """角色"""
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid7, editable=False, verbose_name="主键id")
    role_name = models.CharField(max_length=128, verbose_name="角色名称")
    type = models.CharField(max_length=32, choices=RoleType.choices, default=RoleType.USER, verbose_name="角色类型")
    internal = models.BooleanField(default=False, verbose_name="是否内置角色")
    create_user = models.CharField(max_length=128, verbose_name="创建人", null=True, blank=True)
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        db_table = "role"


class RolePermission(models.Model):
    """角色权限"""
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid7, editable=False, verbose_name="主键id")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name="角色")
    permission_id = models.CharField(max_length=128, verbose_name="权限ID")
    enable = models.BooleanField(default=True, verbose_name="是否启用")
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        db_table = "role_permission"
        unique_together = ('role', 'permission_id')


class RoleMember(models.Model):
    """角色成员"""
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid7, editable=False, verbose_name="主键id")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, verbose_name="角色")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="用户")
    workspace_id = models.CharField(max_length=128, verbose_name="工作空间ID", default="default")
    workspace_name = models.CharField(max_length=128, verbose_name="工作空间名称", default="默认工作空间")
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        db_table = "role_member"
        unique_together = ('role', 'user', 'workspace_id')
