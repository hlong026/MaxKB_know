# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: workspace.py
    @date: 2025/1/27
    @desc: 工作空间管理视图
"""
from django.db import transaction
from django.db.models import Count
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result
from system_manage.models.workspace import Workspace, WorkspaceMember
from users.models import User


class SystemWorkspaceView(APIView):
    """系统工作空间管理"""

    def get(self, request: Request):
        """获取工作空间列表"""
        workspaces = Workspace.objects.annotate(
            user_count=Count('workspacemember')
        ).values('id', 'name', 'user_count', 'create_time', 'update_time').order_by('-create_time')
        return result.success(list(workspaces))

    def post(self, request: Request):
        """创建或更新工作空间"""
        data = request.data
        workspace_id = data.get('id')
        name = data.get('name')

        if not name:
            return result.error('工作空间名称不能为空')

        if workspace_id:
            # 更新
            try:
                workspace = Workspace.objects.get(id=workspace_id)
                workspace.name = name
                workspace.save()
                return result.success({'id': str(workspace.id), 'name': workspace.name})
            except Workspace.DoesNotExist:
                return result.error('工作空间不存在')
        else:
            # 创建
            workspace = Workspace.objects.create(name=name)
            return result.success({'id': str(workspace.id), 'name': workspace.name})

    class Detail(APIView):
        """工作空间详情操作"""

        def delete(self, request: Request, workspace_id: str):
            """删除工作空间"""
            try:
                workspace = Workspace.objects.get(id=workspace_id)
                workspace.delete()
                return result.success(True)
            except Workspace.DoesNotExist:
                return result.error('工作空间不存在')

    class Check(APIView):
        """删除前检查"""

        def get(self, request: Request, workspace_id: str):
            """检查工作空间是否可以删除"""
            try:
                workspace = Workspace.objects.get(id=workspace_id)
                member_count = WorkspaceMember.objects.filter(workspace=workspace).count()
                return result.success({
                    'can_delete': True,
                    'member_count': member_count,
                    'message': f'该工作空间有 {member_count} 个成员'
                })
            except Workspace.DoesNotExist:
                return result.error('工作空间不存在')

    class MemberList(APIView):
        """工作空间成员列表（分页）"""

        def get(self, request: Request, workspace_id: str, current_page: int, page_size: int):
            """获取工作空间成员列表"""
            try:
                workspace = Workspace.objects.get(id=workspace_id)
            except Workspace.DoesNotExist:
                return result.error('工作空间不存在')

            # 搜索参数
            username = request.query_params.get('username', '')

            queryset = WorkspaceMember.objects.filter(workspace=workspace).select_related('user')
            if username:
                queryset = queryset.filter(user__username__icontains=username)

            total = queryset.count()
            offset = (current_page - 1) * page_size
            members = queryset[offset:offset + page_size]

            records = []
            for member in members:
                records.append({
                    'user_relation_id': str(member.id),
                    'user_id': str(member.user.id),
                    'username': member.user.username,
                    'nick_name': member.user.nick_name or member.user.username,
                    'role_id': member.role_id,
                    'role_name': member.role_name,
                })

            return result.success({
                'total': total,
                'records': records
            })

    class AddMember(APIView):
        """添加工作空间成员"""

        @transaction.atomic
        def post(self, request: Request, workspace_id: str):
            """添加成员到工作空间"""
            try:
                workspace = Workspace.objects.get(id=workspace_id)
            except Workspace.DoesNotExist:
                return result.error('工作空间不存在')

            data = request.data
            if not isinstance(data, list):
                data = [data]

            added_count = 0
            for item in data:
                user_ids = item.get('user_ids', [])
                role_ids = item.get('role_ids', ['member'])

                for user_id in user_ids:
                    try:
                        user = User.objects.get(id=user_id)
                        for role_id in role_ids:
                            role_name = self._get_role_name(role_id)
                            WorkspaceMember.objects.get_or_create(
                                workspace=workspace,
                                user=user,
                                role_id=role_id,
                                defaults={'role_name': role_name}
                            )
                            added_count += 1
                    except User.DoesNotExist:
                        continue

            return result.success({'added_count': added_count})

        def _get_role_name(self, role_id: str) -> str:
            """获取角色名称"""
            role_map = {
                'admin': '管理员',
                'member': '成员',
                'viewer': '只读成员',
            }
            return role_map.get(role_id, '成员')

    class RemoveMember(APIView):
        """移除工作空间成员"""

        def post(self, request: Request, workspace_id: str, user_relation_id: str):
            """从工作空间移除成员"""
            try:
                member = WorkspaceMember.objects.get(id=user_relation_id, workspace_id=workspace_id)
                member.delete()
                return result.success(True)
            except WorkspaceMember.DoesNotExist:
                return result.error('成员不存在')


class WorkspaceByUserView(APIView):
    """获取当前用户的工作空间列表"""

    def get(self, request: Request):
        """获取当前用户所属的工作空间"""
        user = request.user
        
        # 获取用户所属的工作空间
        member_workspaces = WorkspaceMember.objects.filter(
            user=user
        ).select_related('workspace').values(
            'workspace__id', 'workspace__name'
        )

        workspaces = [
            {'id': str(m['workspace__id']), 'name': m['workspace__name']}
            for m in member_workspaces
        ]

        # 如果用户没有任何工作空间，返回默认工作空间
        if not workspaces:
            workspaces = [{'id': 'default', 'name': '默认工作空间'}]

        return result.success(workspaces)
