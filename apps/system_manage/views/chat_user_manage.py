# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: chat_user_manage.py
    @date: 2025/1/27
    @desc: 对话用户管理视图（系统级和工作空间级）
"""
from django.db import transaction
from django.db.models import Q
from django.contrib.auth.hashers import make_password
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result
from system_manage.models.chat_user import (
    ChatUser, UserGroup, UserGroupRelation
)


class SystemChatUserView(APIView):
    """系统对话用户管理"""

    class List(APIView):
        """获取对话用户列表（不分页）"""
        def get(self, request: Request):
            users = ChatUser.objects.filter(is_active=True).values(
                'id', 'username', 'nick_name', 'email', 'phone', 'source'
            )
            return result.success(list(users))

    class Page(APIView):
        """获取对话用户列表（分页）"""
        def get(self, request: Request, current_page: int, page_size: int):
            username = request.query_params.get('username', '')
            nick_name = request.query_params.get('nick_name', '')
            username_or_nickname = request.query_params.get('username_or_nickname', '')
            source = request.query_params.get('source', '')

            queryset = ChatUser.objects.filter(is_active=True)

            if username_or_nickname:
                queryset = queryset.filter(
                    Q(username__icontains=username_or_nickname) |
                    Q(nick_name__icontains=username_or_nickname)
                )
            if username:
                queryset = queryset.filter(username__icontains=username)
            if nick_name:
                queryset = queryset.filter(nick_name__icontains=nick_name)
            if source:
                queryset = queryset.filter(source=source)

            total = queryset.count()
            offset = (current_page - 1) * page_size
            users = queryset.order_by('-create_time')[offset:offset + page_size]

            records = []
            for user in users:
                # 获取用户所属的用户组
                groups = UserGroupRelation.objects.filter(user=user).select_related('group')
                group_list = [{'id': str(g.group.id), 'name': g.group.name} for g in groups]
                
                records.append({
                    'id': str(user.id),
                    'username': user.username,
                    'nick_name': user.nick_name or user.username,
                    'email': user.email or '',
                    'phone': user.phone or '',
                    'source': user.source,
                    'is_active': user.is_active,
                    'create_time': user.create_time.isoformat() if user.create_time else None,
                    'user_group_list': group_list,
                })

            return result.success({
                'total': total,
                'records': records
            })

    def post(self, request: Request):
        """创建对话用户"""
        data = request.data
        username = data.get('username')
        nick_name = data.get('nick_name', username)
        password = data.get('password', 'MaxKB@123..')
        email = data.get('email', '')
        phone = data.get('phone', '')

        if not username:
            return result.error('用户名不能为空')

        if ChatUser.objects.filter(username=username).exists():
            return result.error('用户名已存在')

        user = ChatUser.objects.create(
            username=username,
            nick_name=nick_name,
            password=make_password(password),
            email=email,
            phone=phone,
            source='LOCAL'
        )

        return result.success({
            'id': str(user.id),
            'username': user.username,
            'nick_name': user.nick_name
        })

    class Operate(APIView):
        """对话用户操作"""

        def put(self, request: Request, user_id: str):
            """更新对话用户"""
            try:
                user = ChatUser.objects.get(id=user_id)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')

            data = request.data
            if 'nick_name' in data:
                user.nick_name = data['nick_name']
            if 'email' in data:
                user.email = data['email']
            if 'phone' in data:
                user.phone = data['phone']
            
            user.save()
            return result.success({
                'id': str(user.id),
                'username': user.username,
                'nick_name': user.nick_name
            })

        def delete(self, request: Request, user_id: str):
            """删除对话用户"""
            try:
                user = ChatUser.objects.get(id=user_id)
                user.is_active = False
                user.save()
                return result.success(True)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')

    class RePassword(APIView):
        """重置对话用户密码"""

        def put(self, request: Request, user_id: str):
            try:
                user = ChatUser.objects.get(id=user_id)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')

            password = request.data.get('password', 'MaxKB@123..')
            user.password = make_password(password)
            user.save()
            return result.success(True)

    class BatchAddGroup(APIView):
        """批量添加用户到用户组"""

        @transaction.atomic
        def post(self, request: Request):
            data = request.data
            user_ids = data.get('user_ids', [])
            group_ids = data.get('group_ids', [])

            if not user_ids or not group_ids:
                return result.error('参数不完整')

            added = 0
            for user_id in user_ids:
                try:
                    user = ChatUser.objects.get(id=user_id)
                    for group_id in group_ids:
                        try:
                            group = UserGroup.objects.get(id=group_id)
                            UserGroupRelation.objects.get_or_create(user=user, group=group)
                            added += 1
                        except UserGroup.DoesNotExist:
                            pass
                except ChatUser.DoesNotExist:
                    pass

            return result.success({'added_count': added})

    class BatchDelete(APIView):
        """批量删除对话用户"""

        @transaction.atomic
        def post(self, request: Request):
            user_ids = request.data
            if not isinstance(user_ids, list):
                user_ids = [user_ids]

            deleted = ChatUser.objects.filter(id__in=user_ids).update(is_active=False)
            return result.success({'deleted_count': deleted})

    class SyncTypes(APIView):
        """获取同步类型"""
        def get(self, request: Request):
            # 返回支持的同步类型
            return result.success([
                {'id': 'LDAP', 'name': 'LDAP'},
                {'id': 'CAS', 'name': 'CAS'},
                {'id': 'OIDC', 'name': 'OIDC'},
            ])

    class Sync(APIView):
        """同步用户"""
        def post(self, request: Request, sync_type: str):
            # 社区版不支持同步，返回成功但不执行
            return result.success({'synced_count': 0, 'message': '社区版不支持用户同步'})


class WorkspaceChatUserView(APIView):
    """工作空间对话用户管理（与系统级相同）"""

    class List(APIView):
        def get(self, request: Request):
            users = ChatUser.objects.filter(is_active=True).values(
                'id', 'username', 'nick_name', 'email', 'phone', 'source'
            )
            return result.success(list(users))

    class Page(APIView):
        def get(self, request: Request, current_page: int, page_size: int):
            username_or_nickname = request.query_params.get('username_or_nickname', '')
            source = request.query_params.get('source', '')

            queryset = ChatUser.objects.filter(is_active=True)

            if username_or_nickname:
                queryset = queryset.filter(
                    Q(username__icontains=username_or_nickname) |
                    Q(nick_name__icontains=username_or_nickname)
                )
            if source:
                queryset = queryset.filter(source=source)

            total = queryset.count()
            offset = (current_page - 1) * page_size
            users = queryset.order_by('-create_time')[offset:offset + page_size]

            records = []
            for user in users:
                groups = UserGroupRelation.objects.filter(user=user).select_related('group')
                group_list = [{'id': str(g.group.id), 'name': g.group.name} for g in groups]
                
                records.append({
                    'id': str(user.id),
                    'username': user.username,
                    'nick_name': user.nick_name or user.username,
                    'email': user.email or '',
                    'phone': user.phone or '',
                    'source': user.source,
                    'user_group_list': group_list,
                })

            return result.success({'total': total, 'records': records})

    def post(self, request: Request):
        data = request.data
        username = data.get('username')
        nick_name = data.get('nick_name', username)
        password = data.get('password', 'MaxKB@123..')

        if not username:
            return result.error('用户名不能为空')
        if ChatUser.objects.filter(username=username).exists():
            return result.error('用户名已存在')

        user = ChatUser.objects.create(
            username=username,
            nick_name=nick_name,
            password=make_password(password),
            source='LOCAL'
        )
        return result.success({'id': str(user.id), 'username': user.username})

    class Operate(APIView):
        def put(self, request: Request, user_id: str):
            try:
                user = ChatUser.objects.get(id=user_id)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')

            data = request.data
            if 'nick_name' in data:
                user.nick_name = data['nick_name']
            if 'email' in data:
                user.email = data['email']
            if 'phone' in data:
                user.phone = data['phone']
            user.save()
            return result.success({'id': str(user.id)})

        def delete(self, request: Request, user_id: str):
            try:
                user = ChatUser.objects.get(id=user_id)
                user.is_active = False
                user.save()
                return result.success(True)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')

    class RePassword(APIView):
        def put(self, request: Request, user_id: str):
            try:
                user = ChatUser.objects.get(id=user_id)
            except ChatUser.DoesNotExist:
                return result.error('用户不存在')
            password = request.data.get('password', 'MaxKB@123..')
            user.password = make_password(password)
            user.save()
            return result.success(True)

    class BatchAddGroup(APIView):
        @transaction.atomic
        def post(self, request: Request):
            user_ids = request.data.get('user_ids', [])
            group_ids = request.data.get('group_ids', [])
            added = 0
            for uid in user_ids:
                try:
                    user = ChatUser.objects.get(id=uid)
                    for gid in group_ids:
                        try:
                            group = UserGroup.objects.get(id=gid)
                            UserGroupRelation.objects.get_or_create(user=user, group=group)
                            added += 1
                        except UserGroup.DoesNotExist:
                            pass
                except ChatUser.DoesNotExist:
                    pass
            return result.success({'added_count': added})

    class BatchDelete(APIView):
        @transaction.atomic
        def post(self, request: Request):
            user_ids = request.data
            if not isinstance(user_ids, list):
                user_ids = [user_ids]
            deleted = ChatUser.objects.filter(id__in=user_ids).update(is_active=False)
            return result.success({'deleted_count': deleted})
