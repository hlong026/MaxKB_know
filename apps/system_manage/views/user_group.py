# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: user_group.py
    @date: 2025/1/27
    @desc: 用户组管理视图
"""
from django.db import transaction
from django.db.models import Count
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result
from system_manage.models.chat_user import (
    UserGroup, ChatUser, UserGroupRelation
)


class SystemUserGroupView(APIView):
    """系统用户组管理"""

    def get(self, request: Request):
        """获取用户组列表"""
        user_groups = UserGroup.objects.annotate(
            user_count=Count('usergrouprelation')
        ).values('id', 'name', 'user_count')
        return result.success(list(user_groups))

    def post(self, request: Request):
        """创建用户组"""
        data = request.data
        name = data.get('name')
        group_id = data.get('id')

        if not name:
            return result.error('用户组名称不能为空')

        if group_id:
            # 更新
            try:
                group = UserGroup.objects.get(id=group_id)
                group.name = name
                group.save()
                return result.success({'id': str(group.id), 'name': group.name})
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')
        else:
            # 创建
            group = UserGroup.objects.create(name=name)
            return result.success({'id': str(group.id), 'name': group.name})

    class Detail(APIView):
        """用户组详情操作"""

        def delete(self, request: Request, user_group_id: str):
            """删除用户组"""
            try:
                group = UserGroup.objects.get(id=user_group_id)
                group.delete()
                return result.success(True)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

    class MemberList(APIView):
        """用户组成员列表"""

        def get(self, request: Request, user_group_id: str, current_page: int, page_size: int):
            """获取用户组成员列表"""
            try:
                group = UserGroup.objects.get(id=user_group_id)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

            # 搜索参数
            username = request.query_params.get('username', '')
            nick_name = request.query_params.get('nick_name', '')
            source = request.query_params.get('source', '')

            # 获取用户组的用户
            user_ids = UserGroupRelation.objects.filter(
                group=group
            ).values_list('user_id', flat=True)

            queryset = ChatUser.objects.filter(id__in=user_ids, is_active=True)

            if username:
                queryset = queryset.filter(username__icontains=username)
            if nick_name:
                queryset = queryset.filter(nick_name__icontains=nick_name)
            if source:
                queryset = queryset.filter(source=source)

            total = queryset.count()
            offset = (current_page - 1) * page_size
            users = queryset[offset:offset + page_size]

            records = []
            for user in users:
                records.append({
                    'id': str(user.id),
                    'username': user.username,
                    'nick_name': user.nick_name or user.username,
                    'source': user.source,
                    'email': user.email or '',
                    'phone': user.phone or '',
                })

            return result.success({
                'total': total,
                'records': records
            })

    class AddMember(APIView):
        """添加用户组成员"""

        @transaction.atomic
        def post(self, request: Request, user_group_id: str):
            """添加成员到用户组"""
            try:
                group = UserGroup.objects.get(id=user_group_id)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

            data = request.data
            user_ids = data.get('user_ids', [])
            if not isinstance(user_ids, list):
                user_ids = [user_ids]

            added_count = 0
            for user_id in user_ids:
                try:
                    user = ChatUser.objects.get(id=user_id)
                    UserGroupRelation.objects.get_or_create(
                        user=user,
                        group=group
                    )
                    added_count += 1
                except ChatUser.DoesNotExist:
                    continue

            return result.success({'added_count': added_count})

    class RemoveMember(APIView):
        """移除用户组成员"""

        @transaction.atomic
        def post(self, request: Request, user_group_id: str):
            """从用户组移除成员"""
            data = request.data
            user_ids = data.get('user_ids', [])
            if not isinstance(user_ids, list):
                user_ids = [user_ids]

            deleted_count = UserGroupRelation.objects.filter(
                group_id=user_group_id,
                user_id__in=user_ids
            ).delete()[0]

            return result.success({'deleted_count': deleted_count})


class WorkspaceUserGroupView(APIView):
    """工作空间用户组管理（与系统用户组相同，但路径不同）"""

    def get(self, request: Request):
        """获取用户组列表"""
        user_groups = UserGroup.objects.annotate(
            user_count=Count('usergrouprelation')
        ).values('id', 'name', 'user_count')
        return result.success(list(user_groups))

    def post(self, request: Request):
        """创建用户组"""
        data = request.data
        name = data.get('name')
        group_id = data.get('id')

        if not name:
            return result.error('用户组名称不能为空')

        if group_id:
            try:
                group = UserGroup.objects.get(id=group_id)
                group.name = name
                group.save()
                return result.success({'id': str(group.id), 'name': group.name})
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')
        else:
            group = UserGroup.objects.create(name=name)
            return result.success({'id': str(group.id), 'name': group.name})

    class Detail(APIView):
        def delete(self, request: Request, user_group_id: str):
            try:
                group = UserGroup.objects.get(id=user_group_id)
                group.delete()
                return result.success(True)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

    class MemberList(APIView):
        def get(self, request: Request, user_group_id: str, current_page: int, page_size: int):
            try:
                group = UserGroup.objects.get(id=user_group_id)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

            username = request.query_params.get('username', '')
            nick_name = request.query_params.get('nick_name', '')
            source = request.query_params.get('source', '')

            user_ids = UserGroupRelation.objects.filter(group=group).values_list('user_id', flat=True)
            queryset = ChatUser.objects.filter(id__in=user_ids, is_active=True)

            if username:
                queryset = queryset.filter(username__icontains=username)
            if nick_name:
                queryset = queryset.filter(nick_name__icontains=nick_name)
            if source:
                queryset = queryset.filter(source=source)

            total = queryset.count()
            offset = (current_page - 1) * page_size
            users = queryset[offset:offset + page_size]

            records = [{
                'id': str(u.id),
                'username': u.username,
                'nick_name': u.nick_name or u.username,
                'source': u.source,
            } for u in users]

            return result.success({'total': total, 'records': records})

    class AddMember(APIView):
        @transaction.atomic
        def post(self, request: Request, user_group_id: str):
            try:
                group = UserGroup.objects.get(id=user_group_id)
            except UserGroup.DoesNotExist:
                return result.error('用户组不存在')

            user_ids = request.data.get('user_ids', [])
            if not isinstance(user_ids, list):
                user_ids = [user_ids]

            added = 0
            for uid in user_ids:
                try:
                    user = ChatUser.objects.get(id=uid)
                    UserGroupRelation.objects.get_or_create(user=user, group=group)
                    added += 1
                except ChatUser.DoesNotExist:
                    pass
            return result.success({'added_count': added})

    class RemoveMember(APIView):
        @transaction.atomic
        def post(self, request: Request, user_group_id: str):
            user_ids = request.data.get('user_ids', [])
            if not isinstance(user_ids, list):
                user_ids = [user_ids]
            deleted = UserGroupRelation.objects.filter(
                group_id=user_group_id, user_id__in=user_ids
            ).delete()[0]
            return result.success({'deleted_count': deleted})
