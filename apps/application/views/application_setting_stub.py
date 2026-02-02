# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: application_setting_stub.py
    @date: 2025/1/27
    @desc: 应用设置 API 的空实现（用于社区版兼容）
"""
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result

__all__ = ['ApplicationSettingView']


class ApplicationSettingView(APIView):
    """应用设置（企业版功能）"""

    def get(self, request: Request, workspace_id: str, application_id: str):
        """返回默认设置，社区版返回基础配置"""
        return result.success({
            'show_source': True,
            'show_history': True,
            'draggable': True,
            'show_guide': False,
            'avatar': '',
            'show_avatar': True,
            'float_icon': '',
            'disclaimer': False,
            'disclaimer_value': '',
            'custom_theme': {
                'theme_color': '',
                'header_font_color': 'rgb(100, 106, 115)'
            },
            'user_avatar': '',
            'show_user_avatar': False,
            'float_location': {
                'x': {'type': 'right', 'value': 0},
                'y': {'type': 'bottom', 'value': 30}
            },
            'chat_background': ''
        })

    def put(self, request: Request, workspace_id: str, application_id: str):
        """更新设置（社区版不支持，直接返回成功）"""
        return result.success({})
