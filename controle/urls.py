from django.urls import path
from . import views # Aqui funciona, pois views.py está na mesma pasta

urlpatterns = [
    path('', views.home, name='home'),                      # Raiz: http://127.0.0.1:8000/
    path('dashboard/', views.dashboard, name='dashboard'),  # Relatórios
    path('ponto/', views.bater_ponto, name='bater_ponto'),  # Bater Ponto
    path('exportar/', views.exportar_excel, name='exportar_excel'),
]