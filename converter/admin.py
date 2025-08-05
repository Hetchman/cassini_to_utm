from django.contrib import admin
from .models import ConversionHistory, TransformationParameters


@admin.register(ConversionHistory)
class ConversionHistoryAdmin(admin.ModelAdmin):
    list_display = ('user', 'conversion_type', 'input_x', 'input_y', 'output_x', 'output_y', 'created_at')
    search_fields = ('user__username', 'conversion_type')
    list_filter = ('conversion_type', 'created_at')


@admin.register(TransformationParameters)
class TransformationParametersAdmin(admin.ModelAdmin):
    list_display = ('name', 'a_parameter', 'b_parameter', 'tx_parameter', 'ty_parameter', 'is_default', 'created_at')
    search_fields = ('name',)
    list_filter = ('is_default', 'created_at')
