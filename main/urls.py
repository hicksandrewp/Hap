from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('portal/', views.portal, name='portal'),
    path('car-schedule/', views.car_schedule, name='car_schedule'),
    path('work-schedule/<str:user>/', views.work_schedule, name='work_schedule'),
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('change-password/', views.change_password, name='change_password'),
]

