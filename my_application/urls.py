from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),

    path('leads/', views.lead_list, name='lead_list'),
    path('leads/add/', views.lead_create, name='lead_create'),
    path('leads/<int:pk>/', views.lead_detail, name='lead_detail'),
    path('leads/<int:pk>/edit/', views.lead_update, name='lead_update'),
    path('leads/<int:pk>/delete/', views.lead_delete, name='lead_delete'),

    path('register/', views.register, name='register'),

    path('followups/', views.followup_list, name='followup_list'),
    path('leads/<int:pk>/followup/add/', views.followup_create, name='followup_create'),
    path('followups/<int:pk>/complete/', views.followup_complete, name='followup_complete'),

    path('calendar/', views.calendar_view, name='calendar_view'),

    # Reports
    path('reports/', views.reports, name='reports'),

path('export/excel/', views.export_excel, name='export_excel'),
path('export/pdf/', views.export_pdf, name='export_pdf'),
path('profile/', views.profile_view, name='profile'),
path('PassKey/', views.PassKey_view, name='PassKey'),

path('leaderboard/', views.leaderboard, name='leaderboard'),

]