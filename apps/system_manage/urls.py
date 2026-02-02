from django.urls import path

from . import views

app_name = "system_manage"
# @formatter:off
urlpatterns = [
    path('workspace/<str:workspace_id>/user_resource_permission/user/<str:user_id>/resource/<str:resource>', views.WorkSpaceUserResourcePermissionView.as_view()),
    path('workspace/<str:workspace_id>/user_resource_permission/user/<str:user_id>/resource/<str:resource>/<int:current_page>/<int:page_size>', views.WorkSpaceUserResourcePermissionView.Page.as_view()),
    path('workspace/<str:workspace_id>/resource_user_permission/resource/<str:target>/resource/<str:resource>', views.WorkspaceResourceUserPermissionView.as_view()),
    path('workspace/<str:workspace_id>/resource_user_permission/resource/<str:target>/resource/<str:resource>/<int:current_page>/<int:page_size>', views.WorkspaceResourceUserPermissionView.Page.as_view()),
    path('workspace/<str:workspace_id>/resource_mapping/<str:resource>/<str:resource_id>/<int:current_page>/<int:page_size>', views.ResourceMappingView.as_view()),
    path('email_setting', views.SystemSetting.Email.as_view()),
    path('profile', views.SystemProfile.as_view()),
    path('valid/<str:valid_type>/<int:valid_count>', views.Valid.as_view()),
    # 外观设置
    path('display/info', views.DisplaySettingView.as_view()),
    path('display/update', views.DisplaySettingUpdateView.as_view()),
    path('display/file/<str:filename>', views.DisplayFileView.as_view()),
    # 系统操作日志（新 API）
    path('log', views.LogManagementView.as_view()),
    path('log/<int:current_page>/<int:page_size>', views.LogManagementView.Page.as_view()),
    path('log/<str:log_id>', views.LogDetailView.as_view()),
    path('log/clean', views.LogDeleteView.as_view()),
    # 操作日志（兼容前端已有接口）
    path('operate_log/<int:current_page>/<int:page_size>', views.OperateLogView.Page.as_view()),
    path('operate_log/menu_operation_option/', views.MenuOperationOptionView.as_view()),
    path('operate_log/export/', views.ExportOperateLogView.as_view()),
    path('operate_log/get_clean_time', views.CleanTimeView.as_view()),
    path('operate_log/save', views.SaveCleanTimeView.as_view()),
    # 工作空间管理
    path('system/workspace', views.SystemWorkspaceView.as_view()),
    path('system/workspace/<str:workspace_id>', views.SystemWorkspaceView.Detail.as_view()),
    path('system/workspace/<str:workspace_id>/check', views.SystemWorkspaceView.Check.as_view()),
    path('system/workspace/<str:workspace_id>/user_list/<int:current_page>/<int:page_size>', views.SystemWorkspaceView.MemberList.as_view()),
    path('system/workspace/<str:workspace_id>/add_member', views.SystemWorkspaceView.AddMember.as_view()),
    path('system/workspace/<str:workspace_id>/remove_member/<str:user_relation_id>', views.SystemWorkspaceView.RemoveMember.as_view()),
    # 用户工作空间
    path('workspace/by_user', views.WorkspaceByUserView.as_view()),
    # 角色管理
    path('system/role', views.SystemRoleView.as_view()),
    path('system/role/<str:role_id>', views.SystemRoleView.Detail.as_view()),
    path('system/role/template/<str:role_type>', views.SystemRoleView.Template.as_view()),
    path('system/role/<str:role_id>/permission', views.SystemRoleView.Permission.as_view()),
    path('system/role/<str:role_id>/user_list/<int:current_page>/<int:page_size>', views.SystemRoleView.MemberList.as_view()),
    path('system/role/<str:role_id>/add_member', views.SystemRoleView.AddMember.as_view()),
    path('system/role/<str:role_id>/remove_member/<str:user_relation_id>', views.SystemRoleView.RemoveMember.as_view()),
    # 对话用户管理 - 资源用户组
    path('workspace/<str:workspace_id>/<str:resource_type>/<str:resource_id>/user_group', views.ResourceUserGroupView.as_view()),
    path('workspace/<str:workspace_id>/<str:resource_type>/<str:resource_id>/user_group_id/<str:user_group_id>/<int:current_page>/<int:page_size>', views.ResourceUserGroupUserView.as_view()),
    path('workspace/<str:workspace_id>/<str:resource_type>/<str:resource_id>/user_group_id/<str:user_group_id>', views.ResourceUserGroupUserView.as_view()),
    # 系统用户组管理
    path('system/group', views.SystemUserGroupView.as_view()),
    path('system/group/<str:user_group_id>', views.SystemUserGroupView.Detail.as_view()),
    path('system/group/<str:user_group_id>/user_list/<int:current_page>/<int:page_size>', views.SystemUserGroupView.MemberList.as_view()),
    path('system/group/<str:user_group_id>/add_member', views.SystemUserGroupView.AddMember.as_view()),
    path('system/group/<str:user_group_id>/remove_member', views.SystemUserGroupView.RemoveMember.as_view()),
    # 工作空间用户组管理
    path('workspace/group', views.WorkspaceUserGroupView.as_view()),
    path('workspace/group/<str:user_group_id>', views.WorkspaceUserGroupView.Detail.as_view()),
    path('workspace/group/<str:user_group_id>/user_list/<int:current_page>/<int:page_size>', views.WorkspaceUserGroupView.MemberList.as_view()),
    path('workspace/group/<str:user_group_id>/add_member', views.WorkspaceUserGroupView.AddMember.as_view()),
    path('workspace/group/<str:user_group_id>/remove_member', views.WorkspaceUserGroupView.RemoveMember.as_view()),
    # 系统对话用户管理
    path('system/chat_user', views.SystemChatUserView.as_view()),
    path('system/chat_user/list', views.SystemChatUserView.List.as_view()),
    path('system/chat_user/user_manage/<int:current_page>/<int:page_size>', views.SystemChatUserView.Page.as_view()),
    path('system/chat_user/<str:user_id>', views.SystemChatUserView.Operate.as_view()),
    path('system/chat_user/<str:user_id>/re_password', views.SystemChatUserView.RePassword.as_view()),
    path('system/chat_user/batch_add_group', views.SystemChatUserView.BatchAddGroup.as_view()),
    path('system/chat_user/batch_delete', views.SystemChatUserView.BatchDelete.as_view()),
    path('system/chat_user/sync_types', views.SystemChatUserView.SyncTypes.as_view()),
    path('system/chat_user/sync/<str:sync_type>', views.SystemChatUserView.Sync.as_view()),
    # 工作空间对话用户管理
    path('workspace/chat_user', views.WorkspaceChatUserView.as_view()),
    path('workspace/chat_user/list', views.WorkspaceChatUserView.List.as_view()),
    path('workspace/chat_user/user_manage/<int:current_page>/<int:page_size>', views.WorkspaceChatUserView.Page.as_view()),
    path('workspace/chat_user/<str:user_id>', views.WorkspaceChatUserView.Operate.as_view()),
    path('workspace/chat_user/<str:user_id>/re_password', views.WorkspaceChatUserView.RePassword.as_view()),
    path('workspace/chat_user/batch_add_group', views.WorkspaceChatUserView.BatchAddGroup.as_view()),
    path('workspace/chat_user/batch_delete', views.WorkspaceChatUserView.BatchDelete.as_view()),
    # 认证设置
    path('auth/<str:auth_type>/detail', views.AuthSettingView.Detail.as_view()),
    path('auth/<str:auth_type>/info', views.AuthSettingView.Info.as_view()),
    path('auth/connection', views.AuthSettingView.Connection.as_view()),
    path('auth/setting', views.AuthLoginSettingView.as_view()),
    path('login/auth/setting', views.LoginAuthSettingView.as_view()),
    path('loginauth/<str:auth_type>/detail', views.LoginAuthDetailView.as_view()),
    # 平台来源设置
    path('platform/source', views.PlatformSourceView.as_view()),
    # 对话用户认证设置
    path('chat_user/auth/<str:auth_type>/detail', views.ChatUserAuthSettingView.Detail.as_view()),
    path('chat_user/auth/<str:auth_type>/info', views.ChatUserAuthSettingView.Info.as_view()),
    path('chat_user/auth/connection', views.ChatUserAuthSettingView.Connection.as_view()),
    path('chat_user/auth/platform/source', views.ChatUserAuthSettingView.Platform.Source.as_view()),
]
