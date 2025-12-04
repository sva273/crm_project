from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .viewsets import ClientViewSet, DealViewSet, TaskViewSet, ActivityViewSet

router = DefaultRouter()
router.register(r'clients', ClientViewSet, basename='client')
router.register(r'deals', DealViewSet, basename='deal')
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'activities', ActivityViewSet, basename='activity')

urlpatterns = [
    path('', include(router.urls)),
]

