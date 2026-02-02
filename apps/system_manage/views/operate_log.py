# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: operate_log.py
    @date: 2025/1/26
    @desc: 操作日志 API（兼容前端已有接口）
"""
from django.db.models import QuerySet
from drf_spectacular.utils import extend_schema
from rest_framework.request import Request
from rest_framework.views import APIView
from django.utils.translation import gettext_lazy as _
from django.http import HttpResponse
import json
import csv
from io import StringIO

from common.auth import TokenAuth
from common.db.search import page_search
from common.result import result
from common.constants.permission_constants import RoleConstants
from common.auth.authentication import has_permissions
from system_manage.models.log_management import Log
from system_manage.models.system_setting import SystemSetting as SystemSettingModel, SettingType

__all__ = ['OperateLogView', 'MenuOperationOptionView', 'ExportOperateLogView', 'CleanTimeView', 'SaveCleanTimeView']


class OperateLogView(APIView):
    """操作日志视图"""
    authentication_classes = [TokenAuth]

    class Page(APIView):
        """分页查询"""
        authentication_classes = [TokenAuth]

        @extend_schema(summary="分页获取操作日志", tags=['操作日志'])
        @has_permissions(RoleConstants.ADMIN)
        def get(self, request: Request, current_page: int, page_size: int):
            queryset = OperateLogView._build_query(request)
            return result.success(page_search(
                current_page, page_size,
                queryset.order_by('-create_time'),
                lambda log: OperateLogView._serialize_log(log)
            ))

    @staticmethod
    def _build_query(request: Request) -> QuerySet:
        """构建查询条件"""
        queryset = QuerySet(Log)
        
        # 时间范围
        start_time = request.query_params.get('start_time')
        if start_time:
            queryset = queryset.filter(create_time__gte=start_time)
        
        end_time = request.query_params.get('end_time')
        if end_time:
            queryset = queryset.filter(create_time__lte=end_time + ' 23:59:59')
        
        # 用户名
        user = request.query_params.get('user')
        if user:
            queryset = queryset.filter(user__username__icontains=user)
        
        # 状态
        status = request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=int(status))
        
        # IP 地址
        ip_address = request.query_params.get('ip_address')
        if ip_address:
            queryset = queryset.filter(ip_address__icontains=ip_address)
        
        # 菜单筛选
        menu = request.query_params.get('menu')
        if menu:
            try:
                menu_list = json.loads(menu)
                if menu_list:
                    queryset = queryset.filter(menu__in=menu_list)
            except:
                pass
        
        # 工作空间筛选
        workspace_ids = request.query_params.get('workspace_ids')
        if workspace_ids:
            try:
                ws_list = json.loads(workspace_ids)
                if ws_list:
                    queryset = queryset.filter(workspace_id__in=ws_list)
            except:
                pass
        
        return queryset

    @staticmethod
    def _serialize_log(log):
        """序列化日志"""
        return {
            'id': str(log.id),
            'menu': log.menu,
            'menu_label': _(log.menu),
            'operate': log.operate,
            'operation_object': log.operation_object,
            'user': log.user,
            'status': log.status,
            'ip_address': log.ip_address,
            'details': log.details,
            'workspace_id': log.workspace_id,
            'workspace_name': log.workspace_id,  # 简化处理
            'create_time': log.create_time.isoformat() if log.create_time else None,
        }


class MenuOperationOptionView(APIView):
    """获取菜单操作选项"""
    authentication_classes = [TokenAuth]

    @extend_schema(summary="获取菜单操作选项", tags=['操作日志'])
    @has_permissions(RoleConstants.ADMIN)
    def get(self, request: Request):
        menus = Log.objects.values('menu').distinct()
        return result.success([
            {'menu': m['menu'], 'menu_label': _(m['menu'])} 
            for m in menus
        ])


class ExportOperateLogView(APIView):
    """导出操作日志"""
    authentication_classes = [TokenAuth]

    @extend_schema(summary="导出操作日志", tags=['操作日志'])
    @has_permissions(RoleConstants.ADMIN)
    def post(self, request: Request):
        queryset = OperateLogView._build_query(request)
        logs = queryset.order_by('-create_time')[:10000]
        
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['菜单', '操作', '操作对象', '用户', '状态', 'IP地址', '时间'])
        
        for log in logs:
            writer.writerow([
                log.menu,
                log.operate,
                log.operation_object.get('name', '') if log.operation_object else '',
                log.user.get('username', '') if log.user else '',
                '成功' if log.status == 200 else '失败',
                log.ip_address,
                log.create_time.strftime('%Y-%m-%d %H:%M:%S') if log.create_time else '',
            ])
        
        response = HttpResponse(output.getvalue().encode('utf-8-sig'), content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="log.csv"'
        return response


class CleanTimeView(APIView):
    """日志清理时间配置"""
    authentication_classes = [TokenAuth]

    @extend_schema(summary="获取日志清理时间", tags=['操作日志'])
    @has_permissions(RoleConstants.ADMIN)
    def get(self, request: Request):
        setting = SystemSettingModel.objects.filter(type=SettingType.LOG).first()
        if setting and setting.meta:
            return result.success(setting.meta.get('clean_time', 180))
        return result.success(180)


class SaveCleanTimeView(APIView):
    """保存日志清理时间"""
    authentication_classes = [TokenAuth]

    @extend_schema(summary="保存日志清理时间", tags=['操作日志'])
    @has_permissions(RoleConstants.ADMIN)
    def post(self, request: Request):
        clean_time = request.data.get('clean_time', 180)
        setting, created = SystemSettingModel.objects.get_or_create(
            type=SettingType.LOG,
            defaults={'meta': {'clean_time': clean_time}}
        )
        if not created:
            setting.meta = {'clean_time': clean_time}
            setting.save()
        return result.success(True)
