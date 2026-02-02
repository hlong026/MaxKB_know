# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: chat_user.py
    @date: 2025/1/27
    @desc: 对话用户管理视图
"""
from django.db import transaction
from django.db.models import Q
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result
from system_manage.models.chat_user import (
    UserGroup, ChatUser, ResourceChatUserAuthorize, 
    ResourceChatUserGroupAuthorize, UserGroupRelation
)


class ResourceUserGroupView(APIView):
    """资源用户组管理 - 获取和编辑资源的用户组授权"""

    def get(self, request: Request, workspace_id: str, resource_type: str, resource_id: str):
        """获取资源的用户组列表"""
        # 获取所有用户组
        user_groups = UserGroup.objects.all()
        
        # 获取该资源已授权的用户组
        authorized = ResourceChatUserGroupAuthorize.objects.filter(
            resource_type=resource_type.upper(),
            resource_id=resource_id,
            workspace_id=workspace_id
        ).values('user_group_id', 'is_auth')
        
        auth_map = {str(a['user_group_id']): a['is_auth'] for a in authorized}
        
        result_list = []
        for group in user_groups:
            result_list.append({
                'id': str(group.id),
                'name': group.name,
                'is_auth': auth_map.get(str(group.id), False)
            })
        
        return result.success(result_list)

    @transaction.atomic
    def put(self, request: Request, workspace_id: str, resource_type: str, resource_id: str):
        """更新资源的用户组授权"""
        data = request.data
        if not isinstance(data, list):
            return result.error('参数格式错误')
        
        for item in data:
            user_group_id = item.get('user_group_id')
            is_auth = item.get('is_auth', False)
            
            if not user_group_id:
                continue
                
            ResourceChatUserGroupAuthorize.objects.update_or_create(
                user_group_id=user_group_id,
                resource_type=resource_type.upper(),
                resource_id=resource_id,
                workspace_id=workspace_id,
                defaults={'is_auth': is_auth}
            )
        
        return result.success(True)


class ResourceUserGroupUserView(APIView):
    """资源用户组的用户管理"""

    def get(self, request: Request, workspace_id: str, resource_type: str, 
            resource_id: str, user_group_id: str, current_page: int, page_size: int):
        """获取用户组的用户列表（分页）"""
        # 搜索参数
        username = request.query_params.get('username', '')
        nick_name = request.query_params.get('nick_name', '')
        source = request.query_params.get('source', '')
        
        # 获取用户组的所有用户
        user_ids = UserGroupRelation.objects.filter(
            group_id=user_group_id
        ).values_list('user_id', flat=True)
        
        queryset = ChatUser.objects.filter(id__in=user_ids, is_active=True)
        
        # 应用搜索条件
        if username:
            queryset = queryset.filter(username__icontains=username)
        if nick_name:
            queryset = queryset.filter(nick_name__icontains=nick_name)
        if source:
            queryset = queryset.filter(source=source)
        
        total = queryset.count()
        offset = (current_page - 1) * page_size
        users = queryset[offset:offset + page_size]
        
        # 获取该资源对这些用户的授权状态
        auth_map = {}
        authorizations = ResourceChatUserAuthorize.objects.filter(
            user_group_id=user_group_id,
            resource_type=resource_type.upper(),
            resource_id=resource_id,
            workspace_id=workspace_id,
            user_id__in=[u.id for u in users]
        ).values('user_id', 'is_auth')
        
        for auth in authorizations:
            auth_map[str(auth['user_id'])] = auth['is_auth']
        
        records = []
        for user in users:
            records.append({
                'id': str(user.id),
                'username': user.username,
                'nick_name': user.nick_name or user.username,
                'source': user.source,
                'is_auth': auth_map.get(str(user.id), False)
            })
        
        return result.success({
            'total': total,
            'records': records
        })

    @transaction.atomic
    def put(self, request: Request, workspace_id: str, resource_type: str, 
            resource_id: str, user_group_id: str):
        """更新用户组中用户的授权状态"""
        data = request.data
        if not isinstance(data, list):
            return result.error('参数格式错误')
        
        for item in data:
            chat_user_id = item.get('chat_user_id')
            is_auth = item.get('is_auth', False)
            
            if not chat_user_id:
                continue
            
            ResourceChatUserAuthorize.objects.update_or_create(
                user_group_id=user_group_id,
                user_id=chat_user_id,
                resource_type=resource_type.upper(),
                resource_id=resource_id,
                workspace_id=workspace_id,
                defaults={'is_auth': is_auth}
            )
        
        return result.success(True)
