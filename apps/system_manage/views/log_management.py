# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: log_management.py
    @date: 2025/1/26
    @desc: 系统操作日志管理
"""
from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes
from rest_framework import serializers
from rest_framework.request import Request
from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _

from common.auth import TokenAuth
from common.db.search import page_search
from common.result import result
from common.constants.permission_constants import RoleConstants
from common.auth.authentication import has_permissions
from system_manage.models.log_management import Log

__all__ = ['LogManagementView', 'LogDetailView', 'LogDeleteView']


class LogSerializer(serializers.ModelSerializer):
    """日志序列化器"""
    class Meta:
        model = Log
        fields = ['id', 'menu', 'operate', 'operation_object', 'user', 'status', 
                  'ip_address', 'details', 'workspace_id', 'create_time']


class LogManagementView(APIView):
    """系统操作日志管理"""
    authentication_classes = [TokenAuth]

    @extend_schema(
        summary="获取操作日志列表",
        parameters=[
            OpenApiParameter(name='menu', description='操作菜单', type=OpenApiTypes.STR, required=False),
            OpenApiParameter(name='operate', description='操作类型', type=OpenApiTypes.STR, required=False),
            OpenApiParameter(name='username', description='用户名', type=OpenApiTypes.STR, required=False),
            OpenApiParameter(name='status', description='状态', type=OpenApiTypes.INT, required=False),
            OpenApiParameter(name='start_time', description='开始时间', type=OpenApiTypes.DATETIME, required=False),
            OpenApiParameter(name='end_time', description='结束时间', type=OpenApiTypes.DATETIME, required=False),
        ],
        tags=['系统日志']
    )
    @has_permissions(RoleConstants.ADMIN)
    def get(self, request: Request):
        """获取所有日志"""
        queryset = self._build_query(request)
        logs = queryset.order_by('-create_time')[:100]
        return result.success([LogSerializer(log).data for log in logs])

    class Page(APIView):
        """分页查询日志"""
        authentication_classes = [TokenAuth]

        @extend_schema(
            summary="分页获取操作日志",
            parameters=[
                OpenApiParameter(name='menu', description='操作菜单', type=OpenApiTypes.STR, required=False),
                OpenApiParameter(name='operate', description='操作类型', type=OpenApiTypes.STR, required=False),
                OpenApiParameter(name='username', description='用户名', type=OpenApiTypes.STR, required=False),
                OpenApiParameter(name='status', description='状态', type=OpenApiTypes.INT, required=False),
                OpenApiParameter(name='start_time', description='开始时间', type=OpenApiTypes.DATETIME, required=False),
                OpenApiParameter(name='end_time', description='结束时间', type=OpenApiTypes.DATETIME, required=False),
            ],
            tags=['系统日志']
        )
        @has_permissions(RoleConstants.ADMIN)
        def get(self, request: Request, current_page: int, page_size: int):
            """分页获取日志"""
            queryset = LogManagementView._build_query_static(request)
            return result.success(page_search(
                current_page, page_size,
                queryset.order_by('-create_time'),
                lambda log: LogSerializer(log).data
            ))

    @staticmethod
    def _build_query_static(request: Request) -> QuerySet:
        """构建查询条件"""
        queryset = QuerySet(Log)
        
        menu = request.query_params.get('menu')
        if menu:
            queryset = queryset.filter(menu__icontains=menu)
        
        operate = request.query_params.get('operate')
        if operate:
            queryset = queryset.filter(operate__icontains=operate)
        
        username = request.query_params.get('username')
        if username:
            queryset = queryset.filter(user__username__icontains=username)
        
        status = request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=int(status))
        
        start_time = request.query_params.get('start_time')
        if start_time:
            queryset = queryset.filter(create_time__gte=start_time)
        
        end_time = request.query_params.get('end_time')
        if end_time:
            queryset = queryset.filter(create_time__lte=end_time)
        
        return queryset

    def _build_query(self, request: Request) -> QuerySet:
        return self._build_query_static(request)


class LogDetailView(APIView):
    """日志详情"""
    authentication_classes = [TokenAuth]

    @extend_schema(
        summary="获取日志详情",
        tags=['系统日志']
    )
    @has_permissions(RoleConstants.ADMIN)
    def get(self, request: Request, log_id: str):
        """获取单条日志详情"""
        try:
            log = Log.objects.get(id=log_id)
            return result.success(LogSerializer(log).data)
        except Log.DoesNotExist:
            return result.error(_("日志不存在"))


class LogDeleteView(APIView):
    """删除日志"""
    authentication_classes = [TokenAuth]

    @extend_schema(
        summary="清理日志",
        tags=['系统日志']
    )
    @has_permissions(RoleConstants.ADMIN)
    def delete(self, request: Request):
        """清理指定时间之前的日志"""
        days = request.query_params.get('days', 30)
        try:
            from datetime import datetime, timedelta
            cutoff = datetime.now() - timedelta(days=int(days))
            deleted, _ = Log.objects.filter(create_time__lt=cutoff).delete()
            return result.success({'deleted': deleted})
        except Exception as e:
            return result.error(str(e))
