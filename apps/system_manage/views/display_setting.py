# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: display_setting.py
    @date: 2025/1/26
    @desc: 外观设置（主题、Logo等）
"""
import os
import uuid

from django.http import FileResponse
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from rest_framework.request import Request
from rest_framework.views import APIView

from common.auth import TokenAuth
from common.auth.authenticate import AnonymousAuthentication
from common.result import result
from system_manage.models.system_setting import SystemSetting as SystemSettingModel, SettingType

__all__ = ['DisplaySettingView', 'DisplaySettingUpdateView', 'DisplayFileView']

# 默认主题配置
DEFAULT_DISPLAY_SETTING = {
    'theme': '#3370FF',
    'icon': '',
    'loginLogo': '',
    'loginImage': '',
    'title': 'MaxKB',
    'slogan': '强大易用的企业级智能体平台',
    'showUserManual': True,
    'userManualUrl': 'https://maxkb.cn/docs/',
    'showForum': True,
    'forumUrl': 'https://bbs.fit2cloud.com/c/mk/11',
    'showProject': True,
    'projectUrl': 'https://github.com/1Panel-dev/MaxKB',
}

# 文件存储目录
DISPLAY_FILE_DIR = '/opt/maxkb/display'


def ensure_dir():
    """确保存储目录存在"""
    if not os.path.exists(DISPLAY_FILE_DIR):
        os.makedirs(DISPLAY_FILE_DIR, exist_ok=True)


def save_file(file, prefix):
    """保存上传的文件"""
    ensure_dir()
    ext = os.path.splitext(file.name)[1] if file.name else '.png'
    filename = f"{prefix}_{uuid.uuid4().hex}{ext}"
    filepath = os.path.join(DISPLAY_FILE_DIR, filename)
    with open(filepath, 'wb') as f:
        for chunk in file.chunks():
            f.write(chunk)
    return filename


def get_file_url(filename):
    """获取文件访问 URL"""
    if not filename:
        return ''
    return f"/api/display/file/{filename}"


class DisplaySettingView(APIView):
    """外观设置视图"""
    authentication_classes = [AnonymousAuthentication]  # 获取外观设置不需要认证，登录页面需要显示

    @extend_schema(
        summary="获取外观设置",
        tags=['外观设置']
    )
    def get(self, request: Request):
        """获取当前外观设置"""
        try:
            setting = SystemSettingModel.objects.filter(type=SettingType.DISPLAY).first()
            if setting and setting.meta:
                data = setting.meta.copy()
                # 转换文件路径为 URL
                for key in ['icon', 'loginLogo', 'loginImage']:
                    if data.get(key) and not data[key].startswith('http'):
                        data[key] = get_file_url(data[key])
                return result.success(data)
            return result.success(DEFAULT_DISPLAY_SETTING)
        except Exception:
            return result.success(DEFAULT_DISPLAY_SETTING)


class DisplaySettingUpdateView(APIView):
    """更新外观设置"""
    authentication_classes = [TokenAuth]
    parser_classes = [MultiPartParser]

    @extend_schema(
        summary="更新外观设置",
        tags=['外观设置']
    )
    def put(self, request: Request):
        """更新外观设置"""
        try:
            data = {}
            
            # 处理文本字段
            text_fields = ['theme', 'title', 'slogan', 'userManualUrl', 'forumUrl', 'projectUrl']
            for field in text_fields:
                if field in request.data:
                    data[field] = request.data.get(field, '')
            
            # 处理布尔字段
            bool_fields = ['showUserManual', 'showForum', 'showProject']
            for field in bool_fields:
                if field in request.data:
                    val = request.data.get(field)
                    data[field] = val in [True, 'true', 'True', '1', 1]
            
            # 处理文件上传
            file_fields = ['icon', 'loginLogo', 'loginImage']
            for field in file_fields:
                if field in request.FILES:
                    file = request.FILES[field]
                    filename = save_file(file, field)
                    data[field] = filename
                elif field in request.data:
                    # 保留原有文件名
                    val = request.data.get(field)
                    if val and isinstance(val, str):
                        # 从 URL 中提取文件名
                        if val.startswith('/api/display/file/'):
                            data[field] = val.replace('/api/display/file/', '')
                        elif not val.startswith('http'):
                            data[field] = val
            
            # 获取现有设置并合并
            setting = SystemSettingModel.objects.filter(type=SettingType.DISPLAY).first()
            if setting:
                existing = setting.meta or {}
                existing.update(data)
                setting.meta = existing
                setting.save()
            else:
                merged = DEFAULT_DISPLAY_SETTING.copy()
                merged.update(data)
                SystemSettingModel.objects.create(type=SettingType.DISPLAY, meta=merged)
            
            return result.success(True)
        except Exception as e:
            return result.error(str(e))


class DisplayFileView(APIView):
    """外观设置文件访问"""
    authentication_classes = [AnonymousAuthentication]  # 文件访问不需要认证

    @extend_schema(
        summary="获取外观设置文件",
        tags=['外观设置']
    )
    def get(self, request: Request, filename: str):
        """获取上传的文件"""
        try:
            filepath = os.path.join(DISPLAY_FILE_DIR, filename)
            if os.path.exists(filepath):
                return FileResponse(open(filepath, 'rb'))
            return result.error("文件不存在", status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return result.error(str(e))
