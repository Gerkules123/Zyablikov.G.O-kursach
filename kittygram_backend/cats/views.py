from django.db import models, transaction
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django.db.models import Q
from .models import Achievement, Cat, AdoptionRequest
from .serializers import (
    AchievementSerializer, CatSerializer, 
    AdoptionRequestSerializer, AdoptionRequestCreateSerializer,
    AdoptionRequestStatusSerializer
)
from .permissions import IsOwnerOrReadOnly
from rest_framework.permissions import IsAuthenticated 

class CatViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly, IsOwnerOrReadOnly]
    queryset = Cat.objects.select_related('owner').prefetch_related('achievements')
    serializer_class = CatSerializer
    pagination_class = PageNumberPagination 

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])  # ← ДОБАВЛЕНО!
    def adopt(self, request, pk=None):
        cat = self.get_object()

        # Нельзя подать заявку на своего кота
        if cat.owner == request.user:
            return Response({'error': 'Нельзя подать заявку на своего кота'},
                            status=status.HTTP_400_BAD_REQUEST)

        # ✅ НОВОЕ: если уже есть одобренная заявка — блокируем
        if AdoptionRequest.objects.filter(cat=cat, status='approved').exists():
            return Response({'error': 'Кот уже усыновлён'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Можно оставить и это (дублирует, но ок)
        if cat.is_adopted:
            return Response({'error': 'Этот кот уже усыновлён'},
                            status=status.HTTP_400_BAD_REQUEST)

        # Нельзя создавать дубликаты pending
        if AdoptionRequest.objects.filter(
            applicant=request.user, cat=cat, status='pending'
        ).exists():
            return Response({'error': 'У вас уже есть активная заявка на этого кота'},
                            status=status.HTTP_400_BAD_REQUEST)

        data = request.data.copy()
        data['cat'] = cat.id

        serializer = AdoptionRequestCreateSerializer(
            data=data,
            context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        serializer.save(applicant=request.user)

        return Response(serializer.data, status=status.HTTP_201_CREATED)

class AchievementViewSet(viewsets.ModelViewSet):
    queryset = Achievement.objects.all()
    serializer_class = AchievementSerializer
    pagination_class = None

# НОВЫЙ VIEWSET: Заявки на усыновление
class AdoptionRequestViewSet(viewsets.ModelViewSet):
    serializer_class = AdoptionRequestSerializer
    pagination_class = PageNumberPagination
    
    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return AdoptionRequest.objects.select_related(
                'cat',
                'applicant',
                'cat__owner'
            )
        return AdoptionRequest.objects.select_related(
            'cat',
            'applicant',
            'cat__owner'
        ).filter(
            models.Q(applicant=user) | models.Q(cat__owner=user)
        )
    
    def get_permissions(self):
        # ✅ ИСПРАВЛЕНО: создавать заявку может любой авторизованный пользователь
        if self.action in ['create']:
            return [permissions.IsAuthenticated()]
        
        # Одобрять/отклонять могут только владелец кота или админ
        elif self.action in ['approve', 'reject']:
            return [permissions.IsAuthenticated()]
        
        # Редактировать/удалять может только админ
        elif self.action in ['update', 'partial_update', 'destroy']:
            return [permissions.IsAdminUser()]
        
        # Остальное доступно авторизованным
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=['patch'])
    @transaction.atomic
    def approve(self, request, pk=None):
        adoption_request = self.get_object()

        # Разрешаем админу ИЛИ владельцу кота
        if not (request.user.is_staff or request.user.is_superuser or adoption_request.cat.owner == request.user):
            return Response({'error': 'Только владелец кота или администратор может одобрять заявки'},
                            status=status.HTTP_403_FORBIDDEN)

        if adoption_request.status != 'pending':
            return Response({'error': f'Заявка уже {adoption_request.get_status_display()}'},
                            status=status.HTTP_400_BAD_REQUEST)

        adoption_request.status = 'approved'
        adoption_request.admin_comment = request.data.get('admin_comment', '')
        adoption_request.save()

        cat = adoption_request.cat
        cat.is_adopted = True
        cat.save()

        serializer = self.get_serializer(adoption_request)
        AdoptionRequest.objects.filter(
            cat=cat,
            status='pending'
        ).exclude(id=adoption_request.id).update(status='rejected')
        return Response(serializer.data)
    
    @action(detail=True, methods=['patch'])
    def reject(self, request, pk=None):
        adoption_request = self.get_object()
    
        if not (request.user.is_staff or request.user.is_superuser or adoption_request.cat.owner == request.user):
            return Response({'error': 'Только владелец кота или администратор может отклонять заявки'},
                            status=status.HTTP_403_FORBIDDEN)
    
        if adoption_request.status != 'pending':
            return Response({'error': f'Заявка уже {adoption_request.get_status_display()}'},
                            status=status.HTTP_400_BAD_REQUEST)
    
        adoption_request.status = 'rejected'
        adoption_request.admin_comment = request.data.get('admin_comment', '')
        adoption_request.save()
    
        serializer = self.get_serializer(adoption_request)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_requests(self, request):
        """Получить свои заявки"""
        requests = AdoptionRequest.objects.filter(applicant=request.user)
        serializer = self.get_serializer(requests, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def pending(self, request):
        """Получить все заявки в статусе 'pending' (только для админа)"""
        if not request.user.is_staff and not request.user.is_superuser:
            return Response(
                {'error': 'Доступно только администратору'},
                status=status.HTTP_403_FORBIDDEN
            )
        requests = AdoptionRequest.objects.filter(status='pending')
        serializer = self.get_serializer(requests, many=True)
        return Response(serializer.data)