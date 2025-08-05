from django.urls import path
from . import views

app_name = 'converter'

urlpatterns = [
    path('', views.IndexView.as_view(), name='index'),
    path('batch/', views.BatchConversionView.as_view(), name='batch'),
    path('history/', views.history_view, name='history'),
    path('about/', views.about_view, name='about'),
    path('api/convert/', views.api_convert, name='api_convert'),
]
