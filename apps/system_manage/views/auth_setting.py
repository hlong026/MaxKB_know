# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: auth_setting.py
    @date: 2025/1/27
    @desc: 认证设置视图（企业版功能的社区版空实现）
"""
from rest_framework.request import Request
from rest_framework.views import APIView

from common.auth.authenticate import AnonymousAuthentication
from common.result import result


class AuthSettingView(APIView):
    """认证设置"""

    class Detail(APIView):
        """获取认证设置详情"""
        def get(self, request: Request, auth_type: str):
            # 返回默认的空配置
            default_configs = {
                'LDAP': {
                    'enable': False,
                    'server': '',
                    'port': 389,
                    'base_dn': '',
                    'bind_dn': '',
                    'bind_password': '',
                    'user_filter': '',
                    'username_attr': 'uid',
                    'email_attr': 'mail',
                    'nick_name_attr': 'cn',
                },
                'CAS': {
                    'enable': False,
                    'server_url': '',
                    'service_url': '',
                },
                'OIDC': {
                    'enable': False,
                    'client_id': '',
                    'client_secret': '',
                    'authorization_endpoint': '',
                    'token_endpoint': '',
                    'userinfo_endpoint': '',
                },
                'OAuth2': {
                    'enable': False,
                    'client_id': '',
                    'client_secret': '',
                    'authorization_url': '',
                    'token_url': '',
                    'userinfo_url': '',
                },
            }
            config = default_configs.get(auth_type.upper(), {'enable': False})
            return result.success(config)

    class Info(APIView):
        """更新认证设置"""
        def put(self, request: Request, auth_type: str):
            # 社区版不支持修改认证设置
            return result.success(True)

    class Connection(APIView):
        """测试连接"""
        def post(self, request: Request):
            # 社区版不支持测试连接
            return result.error('社区版不支持此功能')


class AuthLoginSettingView(APIView):
    """登录设置"""

    def get(self, request: Request):
        """获取登录设置"""
        return result.success({
            'default_login_type': 'LOCAL',
            'enable_register': False,
            'enable_captcha': True,
            'max_login_attempts': 5,
            'lockout_duration': 300,
        })

    def put(self, request: Request):
        """更新登录设置"""
        return result.success(True)


class LoginAuthSettingView(APIView):
    """登录页认证设置（匿名访问）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request):
        """获取登录页认证设置"""
        return result.success({
            'default_value': 'LOCAL',
            'auth_types': [],
            'enable_register': False,
        })


class LoginAuthDetailView(APIView):
    """登录页认证详情（匿名访问）"""
    authentication_classes = [AnonymousAuthentication]

    def get(self, request: Request, auth_type: str):
        """获取登录页认证详情"""
        return result.success({
            'enable': False,
            'type': auth_type,
        })


class PlatformSourceView(APIView):
    """平台来源设置"""

    def get(self, request: Request):
        """获取平台来源配置"""
        return result.success({
            'enable': False,
            'sources': [],
        })

    def post(self, request: Request):
        """更新平台来源配置"""
        return result.success(True)

    def put(self, request: Request):
        """验证平台来源连接"""
        return result.error('社区版不支持此功能')


class ChatUserAuthSettingView(APIView):
    """对话用户认证设置"""

    class Detail(APIView):
        def get(self, request: Request, auth_type: str):
            return result.success({
                'enable': False,
                'type': auth_type,
            })

    class Info(APIView):
        def put(self, request: Request, auth_type: str):
            return result.success(True)

    class Connection(APIView):
        def post(self, request: Request):
            return result.error('社区版不支持此功能')

    class Platform(APIView):
        class Source(APIView):
            def get(self, request: Request):
                return result.success({'enable': False, 'sources': []})

            def post(self, request: Request):
                return result.success(True)

            def put(self, request: Request):
                return result.error('社区版不支持此功能')
