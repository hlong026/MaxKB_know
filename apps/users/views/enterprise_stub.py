# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: enterprise_stub.py
    @date: 2025/1/27
    @desc: 企业版 API 的空实现（用于社区版兼容）
"""
from rest_framework.request import Request
from rest_framework.views import APIView

from common.auth.authenticate import AnonymousAuthentication
from common.result import result

__all__ = [
    'AuthTypesView', 'QrTypeView', 'QrTypeSourceView', 'LoginAuthSettingView',
    'WorkspaceCurrentUserView', 'RoleListCurrentUserView'
]


class AuthTypesView(APIView):
    """第三方登录类型列表（企业版功能）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request):
        """返回空列表，社区版不支持第三方登录"""
        return result.success([])


class QrTypeView(APIView):
    """扫码登录类型列表（企业版功能）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request):
        """返回空列表，社区版不支持扫码登录"""
        return result.success([])


class QrTypeSourceView(APIView):
    """扫码登录来源（企业版功能）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request):
        """返回空数据"""
        return result.success({})


class LoginAuthSettingView(APIView):
    """登录认证设置（企业版功能）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request):
        """返回默认设置，社区版只支持本地登录"""
        return result.success({
            'max_attempts': 5,
            'default_value': 'LOCAL',
        })


class WorkspaceCurrentUserView(APIView):
    """当前用户工作空间列表（企业版功能）"""

    def get(self, request: Request):
        """返回默认工作空间"""
        return result.success([
            {'id': 'default', 'name': '默认工作空间'}
        ])


class RoleListCurrentUserView(APIView):
    """当前用户角色列表（企业版功能）"""

    def get(self, request: Request):
        """返回内置角色列表"""
        return result.success([
            {'id': 'admin', 'name': '管理员'},
            {'id': 'member', 'name': '成员'},
            {'id': 'viewer', 'name': '只读成员'},
        ])