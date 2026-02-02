# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: workspace.py
    @date: 2025/1/27
    @desc: 工作空间模型
"""
import uuid_utils.compat as uuid
from django.db import models

from users.models import User


class Workspace(models.Model):
    """工作空间"""
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid7, editable=False, verbose_name="主键id")
    name = models.CharField(max_length=128, verbose_name="工作空间名称")
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        db_table = "workspace"


class WorkspaceMember(models.Model):
    """工作空间成员"""
    id = models.UUIDField(primary_key=True, max_length=128, default=uuid.uuid7, editable=False, verbose_name="主键id")
    workspace = models.ForeignKey(Workspace, on_delete=models.CASCADE, verbose_name="工作空间")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="用户")
    role_id = models.CharField(max_length=128, verbose_name="角色ID", default="member")
    role_name = models.CharField(max_length=128, verbose_name="角色名称", default="成员")
    create_time = models.DateTimeField(verbose_name="创建时间", auto_now_add=True)
    update_time = models.DateTimeField(verbose_name="修改时间", auto_now=True)

    class Meta:
        db_table = "workspace_member"
        unique_together = ('workspace', 'user', 'role_id')
