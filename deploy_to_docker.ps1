# MaxKB Code Deployment Script
# Copy modified code to Docker container

$containerName = "maxkb"

Write-Host "Deploying code to Docker container..." -ForegroundColor Cyan

# Check if container is running
$running = docker ps --filter "name=$containerName" --format "{{.Names}}"
if (-not $running) {
    Write-Host "Error: Container $containerName is not running" -ForegroundColor Red
    exit 1
}

# Files to copy
$files = @(
    @{src="apps/system_manage/serializers/valid_serializers.py"; dst="/opt/maxkb-app/apps/system_manage/serializers/valid_serializers.py"},
    @{src="apps/system_manage/views/display_setting.py"; dst="/opt/maxkb-app/apps/system_manage/views/display_setting.py"},
    @{src="apps/system_manage/views/operate_log.py"; dst="/opt/maxkb-app/apps/system_manage/views/operate_log.py"},
    @{src="apps/system_manage/views/log_management.py"; dst="/opt/maxkb-app/apps/system_manage/views/log_management.py"},
    @{src="apps/system_manage/views/workspace.py"; dst="/opt/maxkb-app/apps/system_manage/views/workspace.py"},
    @{src="apps/system_manage/views/role.py"; dst="/opt/maxkb-app/apps/system_manage/views/role.py"},
    @{src="apps/system_manage/views/chat_user.py"; dst="/opt/maxkb-app/apps/system_manage/views/chat_user.py"},
    @{src="apps/system_manage/views/user_group.py"; dst="/opt/maxkb-app/apps/system_manage/views/user_group.py"},
    @{src="apps/system_manage/views/chat_user_manage.py"; dst="/opt/maxkb-app/apps/system_manage/views/chat_user_manage.py"},
    @{src="apps/system_manage/views/auth_setting.py"; dst="/opt/maxkb-app/apps/system_manage/views/auth_setting.py"},
    @{src="apps/system_manage/views/__init__.py"; dst="/opt/maxkb-app/apps/system_manage/views/__init__.py"},
    @{src="apps/system_manage/urls.py"; dst="/opt/maxkb-app/apps/system_manage/urls.py"},
    @{src="apps/system_manage/models/system_setting.py"; dst="/opt/maxkb-app/apps/system_manage/models/system_setting.py"},
    @{src="apps/system_manage/models/log_management.py"; dst="/opt/maxkb-app/apps/system_manage/models/log_management.py"},
    @{src="apps/system_manage/models/workspace.py"; dst="/opt/maxkb-app/apps/system_manage/models/workspace.py"},
    @{src="apps/system_manage/models/role.py"; dst="/opt/maxkb-app/apps/system_manage/models/role.py"},
    @{src="apps/system_manage/models/__init__.py"; dst="/opt/maxkb-app/apps/system_manage/models/__init__.py"},
    @{src="apps/system_manage/migrations/0007_workspace.py"; dst="/opt/maxkb-app/apps/system_manage/migrations/0007_workspace.py"},
    @{src="apps/system_manage/migrations/0008_role.py"; dst="/opt/maxkb-app/apps/system_manage/migrations/0008_role.py"},
    @{src="apps/users/views/enterprise_stub.py"; dst="/opt/maxkb-app/apps/users/views/enterprise_stub.py"},
    @{src="apps/users/views/__init__.py"; dst="/opt/maxkb-app/apps/users/views/__init__.py"},
    @{src="apps/users/urls.py"; dst="/opt/maxkb-app/apps/users/urls.py"},
    @{src="apps/application/views/application_setting_stub.py"; dst="/opt/maxkb-app/apps/application/views/application_setting_stub.py"},
    @{src="apps/application/views/__init__.py"; dst="/opt/maxkb-app/apps/application/views/__init__.py"},
    @{src="apps/application/urls.py"; dst="/opt/maxkb-app/apps/application/urls.py"}
)

foreach ($file in $files) {
    if (Test-Path $file.src) {
        docker cp $file.src "${containerName}:$($file.dst)"
        Write-Host "  Copied: $($file.src)" -ForegroundColor Green
    } else {
        Write-Host "  Skipped (not found): $($file.src)" -ForegroundColor Yellow
    }
}

# Restart container
Write-Host "`nRestarting container..." -ForegroundColor Cyan
docker restart $containerName

Start-Sleep -Seconds 5

# Run database migrations
Write-Host "`nRunning database migrations..." -ForegroundColor Cyan
docker exec $containerName python /opt/maxkb-app/apps/manage.py migrate system_manage --noinput

Start-Sleep -Seconds 3

# Check status
$status = docker ps --filter "name=$containerName" --format "{{.Status}}"
Write-Host "`nContainer status: $status" -ForegroundColor Green
Write-Host "Access URL: http://localhost:8080" -ForegroundColor Cyan
Write-Host "Default account: admin / MaxKB@123.." -ForegroundColor Cyan
