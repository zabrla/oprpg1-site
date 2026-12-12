from django.urls import path
from .views import (
    RegistroUsuarioView,
    LoginUsuarioView,
    PersonagemListCreateView,
    PersonagemDetailView,
)

urlpatterns = [
    path("auth/registrar/", RegistroUsuarioView.as_view(), name="auth-registrar"),
    path("auth/login/", LoginUsuarioView.as_view(), name="auth-login"),
    path("personagens/", PersonagemListCreateView.as_view(), name="personagem-list-create"),
    path("personagens/<str:pk>/", PersonagemDetailView.as_view(), name="personagem-detail"),
]