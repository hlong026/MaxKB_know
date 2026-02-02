# coding=utf-8
"""
    @project: MaxKB
    @Author: 自定义开发
    @file: role.py
    @date: 2025/1/27
    @desc: 角色管理视图
"""
from django.db import transaction
from django.db.models import Count
from rest_framework.request import Request
from rest_framework.views import APIView

from common.result import result
from system_manage.models.role import Role, RolePermission, RoleMember, RoleType
from system_manage.models.workspace import Workspace
from users.models import User


# 权限模板定义
PERMISSION_TEMPLATES = {
    'ADMIN': [
        {
            'id': 'system',
            'name': '系统管理',
            'children': [
                {
                    'id': 'system_user',
                    'name': '用户管理',
                    'enable': True,
                    'permission': [
                        {'id': 'system_user_view', 'name': '查看', 'enable': True},
                        {'id': 'system_user_create', 'name': '创建', 'enable': True},
                        {'id': 'system_user_edit', 'name': '编辑', 'enable': True},
                        {'id': 'system_user_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'system_workspace',
                    'name': '工作空间',
                    'enable': True,
                    'permission': [
                        {'id': 'system_workspace_view', 'name': '查看', 'enable': True},
                        {'id': 'system_workspace_create', 'name': '创建', 'enable': True},
                        {'id': 'system_workspace_edit', 'name': '编辑', 'enable': True},
                        {'id': 'system_workspace_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'system_role',
                    'name': '角色管理',
                    'enable': True,
                    'permission': [
                        {'id': 'system_role_view', 'name': '查看', 'enable': True},
                        {'id': 'system_role_create', 'name': '创建', 'enable': True},
                        {'id': 'system_role_edit', 'name': '编辑', 'enable': True},
                        {'id': 'system_role_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'system_setting',
                    'name': '系统设置',
                    'enable': True,
                    'permission': [
                        {'id': 'system_setting_view', 'name': '查看', 'enable': True},
                        {'id': 'system_setting_edit', 'name': '编辑', 'enable': True},
                    ]
                },
            ]
        },
    ],
    'USER': [
        {
            'id': 'resource',
            'name': '资源管理',
            'children': [
                {
                    'id': 'resource_knowledge',
                    'name': '知识库',
                    'enable': True,
                    'permission': [
                        {'id': 'resource_knowledge_view', 'name': '查看', 'enable': True},
                        {'id': 'resource_knowledge_create', 'name': '创建', 'enable': True},
                        {'id': 'resource_knowledge_edit', 'name': '编辑', 'enable': True},
                        {'id': 'resource_knowledge_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'resource_application',
                    'name': '应用',
                    'enable': True,
                    'permission': [
                        {'id': 'resource_application_view', 'name': '查看', 'enable': True},
                        {'id': 'resource_application_create', 'name': '创建', 'enable': True},
                        {'id': 'resource_application_edit', 'name': '编辑', 'enable': True},
                        {'id': 'resource_application_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'resource_model',
                    'name': '模型',
                    'enable': True,
                    'permission': [
                        {'id': 'resource_model_view', 'name': '查看', 'enable': True},
                        {'id': 'resource_model_create', 'name': '创建', 'enable': True},
                        {'id': 'resource_model_edit', 'name': '编辑', 'enable': True},
                        {'id': 'resource_model_delete', 'name': '删除', 'enable': True},
                    ]
                },
                {
                    'id': 'resource_tool',
                    'name': '工具',
                    'enable': True,
                    'permission': [
                        {'id': 'resource_tool_view', 'name': '查看', 'enable': True},
                        {'id': 'resource_tool_create', 'name': '创建', 'enable': True},
                        {'id': 'resource_tool_edit', 'name': '编辑', 'enable': True},
                        {'id': 'resource_tool_delete', 'name': '删除', 'enable': True},
                    ]
                },
            ]
        },
    ],
    'WORKSPACE_MANAGE': [
        {
            'id': 'workspace',
            'name': '工作空间管理',
            'children': [
                {
                    'id': 'workspace_member',
                    'name': '成员管理',
                    'enable': True,
                    'permission': [
                        {'id': 'workspace_member_view', 'name': '查看', 'enable': True},
                        {'id': 'workspace_member_add', 'name': '添加', 'enable': True},
                        {'id': 'workspace_member_remove', 'name': '移除', 'enable': True},
                    ]
                },
                {
                    'id': 'workspace_resource',
                    'name': '资源授权',
                    'enable': True,
                    'permission': [
                        {'id': 'workspace_resource_view', 'name': '查看', 'enable': True},
                        {'id': 'workspace_resource_edit', 'name': '编辑', 'enable': True},
                    ]
                },
            ]
        },
    ],
}


class SystemRoleView(APIView):
    """系统角色管理"""

    def get(self, request: Request):
        """获取角色列表"""
        # 内置角色
        internal_roles = Role.objects.filter(internal=True).annotate(
            user_count=Count('rolemember')
        ).values('id', 'role_name', 'type', 'internal', 'create_user', 'user_count')

        # 自定义角色
        custom_roles = Role.objects.filter(internal=False).annotate(
            user_count=Count('rolemember')
        ).values('id', 'role_name', 'type', 'internal', 'create_user', 'user_count')

        return result.success({
            'internal_role': list(internal_roles),
            'custom_role': list(custom_roles)
        })

    def post(self, request: Request):
        """创建或更新角色"""
        data = request.data
        role_id = data.get('role_id')
        role_name = data.get('role_name')
        role_type = data.get('role_type', RoleType.USER)

        if not role_name:
            return result.error('角色名称不能为空')

        if role_id:
            # 更新
            try:
                role = Role.objects.get(id=role_id)
                if role.internal:
                    return result.error('内置角色不能修改')
                role.role_name = role_name
                role.type = role_type
                role.save()
                return result.success({'id': str(role.id), 'role_name': role.role_name})
            except Role.DoesNotExist:
                return result.error('角色不存在')
        else:
            # 创建
            role = Role.objects.create(
                role_name=role_name,
                type=role_type,
                internal=False,
                create_user=request.user.username if request.user else None
            )
            return result.success({'id': str(role.id), 'role_name': role.role_name})

    class Detail(APIView):
        """角色详情操作"""

        def delete(self, request: Request, role_id: str):
            """删除角色"""
            try:
                role = Role.objects.get(id=role_id)
                if role.internal:
                    return result.error('内置角色不能删除')
                role.delete()
                return result.success(True)
            except Role.DoesNotExist:
                return result.error('角色不存在')

    class Template(APIView):
        """角色权限模板"""

        def get(self, request: Request, role_type: str):
            """获取角色权限模板"""
            template = PERMISSION_TEMPLATES.get(role_type, PERMISSION_TEMPLATES['USER'])
            return result.success(template)

    class Permission(APIView):
        """角色权限"""

        def get(self, request: Request, role_id: str):
            """获取角色权限"""
            try:
                role = Role.objects.get(id=role_id)
            except Role.DoesNotExist:
                return result.error('角色不存在')

            # 获取角色已有权限
            permissions = RolePermission.objects.filter(role=role).values('permission_id', 'enable')
            permission_map = {p['permission_id']: p['enable'] for p in permissions}

            # 获取模板并合并权限状态
            template = PERMISSION_TEMPLATES.get(role.type, PERMISSION_TEMPLATES['USER'])
            result_template = []

            for group in template:
                group_copy = {'id': group['id'], 'name': group['name'], 'children': []}
                for child in group['children']:
                    child_copy = {
                        'id': child['id'],
                        'name': child['name'],
                        'enable': permission_map.get(child['id'], child.get('enable', True)),
                        'permission': []
                    }
                    for perm in child.get('permission', []):
                        child_copy['permission'].append({
                            'id': perm['id'],
                            'name': perm['name'],
                            'enable': permission_map.get(perm['id'], perm.get('enable', True))
                        })
                    group_copy['children'].append(child_copy)
                result_template.append(group_copy)

            return result.success(result_template)

        @transaction.atomic
        def post(self, request: Request, role_id: str):
            """保存角色权限"""
            try:
                role = Role.objects.get(id=role_id)
            except Role.DoesNotExist:
                return result.error('角色不存在')

            data = request.data
            if not isinstance(data, list):
                return result.error('参数格式错误')

            for item in data:
                permission_id = item.get('id')
                enable = item.get('enable', True)
                RolePermission.objects.update_or_create(
                    role=role,
                    permission_id=permission_id,
                    defaults={'enable': enable}
                )

            return result.success(True)

    class MemberList(APIView):
        """角色成员列表"""

        def get(self, request: Request, role_id: str, current_page: int, page_size: int):
            """获取角色成员列表"""
            try:
                role = Role.objects.get(id=role_id)
            except Role.DoesNotExist:
                return result.error('角色不存在')

            username = request.query_params.get('username', '')

            queryset = RoleMember.objects.filter(role=role).select_related('user')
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
                    'workspace_id': member.workspace_id,
                    'workspace_name': member.workspace_name,
                })

            return result.success({
                'total': total,
                'records': records
            })

    class AddMember(APIView):
        """添加角色成员"""

        @transaction.atomic
        def post(self, request: Request, role_id: str):
            """添加成员到角色"""
            try:
                role = Role.objects.get(id=role_id)
            except Role.DoesNotExist:
                return result.error('角色不存在')

            data = request.data
            members = data.get('members', [])

            added_count = 0
            for member_item in members:
                user_ids = member_item.get('user_ids', [])
                workspace_ids = member_item.get('workspace_ids', ['default'])

                for user_id in user_ids:
                    try:
                        user = User.objects.get(id=user_id)
                        for workspace_id in workspace_ids:
                            workspace_name = '默认工作空间'
                            if workspace_id != 'default':
                                try:
                                    ws = Workspace.objects.get(id=workspace_id)
                                    workspace_name = ws.name
                                except Workspace.DoesNotExist:
                                    pass

                            RoleMember.objects.get_or_create(
                                role=role,
                                user=user,
                                workspace_id=workspace_id,
                                defaults={'workspace_name': workspace_name}
                            )
                            added_count += 1
                    except User.DoesNotExist:
                        continue

            return result.success({'added_count': added_count})

    class RemoveMember(APIView):
        """移除角色成员"""

        def delete(self, request: Request, role_id: str, user_relation_id: str):
            """从角色移除成员"""
            try:
                member = RoleMember.objects.get(id=user_relation_id, role_id=role_id)
                member.delete()
                return result.success(True)
            except RoleMember.DoesNotExist:
                return result.error('成员不存在')
