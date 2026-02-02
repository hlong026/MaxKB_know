# coding=utf-8
"""
    @project: MaxKB
    @Author：虎
    @file： valid_serializers.py
    @date：2024/7/8 18:00
    @desc: 已移除社区版数量限制
"""
import re

from django.core import validators
from rest_framework import serializers
from django.utils.translation import gettext_lazy as _


class ValidSerializer(serializers.Serializer):
    valid_type = serializers.CharField(required=True, label=_('type'), validators=[
        validators.RegexValidator(regex=re.compile("^application|knowledge|user$"),
                                  message="类型只支持:application|knowledge|user", code=500)
    ])
    valid_count = serializers.IntegerField(required=True, label=_('check quantity'))

    def valid(self, is_valid=True):
        """数量限制已移除，始终返回 True"""
        if is_valid:
            self.is_valid(raise_exception=True)
        return True
