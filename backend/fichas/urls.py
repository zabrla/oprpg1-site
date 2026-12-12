from django.urls import path
from .views import PersonagemListCreateView, PersonagemDetailView

urlpatterns = [
    path('personagens/', PersonagemListCreateView.as_view(), name='personagens-list'),
    path('personagens/<str:pk>/', PersonagemDetailView.as_view(), name='personagens-detail'),
]