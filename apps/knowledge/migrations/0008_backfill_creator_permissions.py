# coding=utf-8
"""
    @project: MaxKB
    @Author：Kiro
    @file： 0008_backfill_creator_permissions.py
    @date：2026/1/26
    @desc: 为现有知识库的创建者补充权限记录
"""
from django.db import migrations


def backfill_creator_permissions(apps, schema_editor):
    """
    为现有知识库的创建者补充 VIEW + MANAGE 权限
    只处理那些创建者还没有权限记录的知识库
    """
    Knowledge = apps.get_model('knowledge', 'Knowledge')
    WorkspaceUserResourcePermission = apps.get_model('system_manage', 'WorkspaceUserResourcePermission')
    
    # 获取所有知识库
    knowledge_list = Knowledge.objects.all()
    
    permissions_to_create = []
    for knowledge in knowledge_list:
        if knowledge.user_id is None:
            continue
            
        # 检查创建者是否已有权限记录
        existing = WorkspaceUserResourcePermission.objects.filter(
            workspace_id=knowledge.workspace_id,
            user_id=knowledge.user_id,
            auth_target_type='KNOWLEDGE',
            target=str(knowledge.id)
        ).exists()
        
        if not existing:
            permissions_to_create.append(
                WorkspaceUserResourcePermission(
                    workspace_id=knowledge.workspace_id,
                    user_id=knowledge.user_id,
                    auth_target_type='KNOWLEDGE',
                    target=str(knowledge.id),
                    auth_type='RESOURCE_PERMISSION_GROUP',
                    permission_list=['VIEW', 'MANAGE']
                )
            )
    
    # 批量创建权限记录
    if permissions_to_create:
        WorkspaceUserResourcePermission.objects.bulk_create(permissions_to_create)
        print(f"Created {len(permissions_to_create)} permission records for knowledge creators")


def reverse_backfill(apps, schema_editor):
    """
    回滚操作：不删除权限记录，因为可能会影响手动添加的权限
    """
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('knowledge', '0007_remove_knowledgeworkflowversion_workflow_and_more'),
        ('system_manage', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(backfill_creator_permissions, reverse_backfill),
    ]
