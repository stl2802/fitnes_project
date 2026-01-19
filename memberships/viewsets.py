from datetime import timedelta

from django.utils import timezone
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Membership, Visit
from .serializers import MembershipSerializer, VisitSerializer


class MembershipViewSet(viewsets.ModelViewSet):
    queryset = Membership.objects.all()
    serializer_class = MembershipSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_superuser:
            return Membership.objects.all()
        return Membership.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get'], url_path='active')
    def active_memberships(self, request):
        active = self.get_queryset().filter(status=Membership.Status.ACTIVE)
        page = self.paginate_queryset(active)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=True, methods=['post'])
    def charge(self, request, pk=None):
        if not request.data.get('amount'):
            return Response(
                {'error': 'Укажите сумму для пополнения'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        elif not request.data.get('amount').isdigit():
            return Response(
                {'error': 'Сумма должна быть числом'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        elif request.data.get('amount') < 0:
            return Response(
                {'error': 'Сумма не может быть отрицательной'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        membership = self.get_object()

        amount = request.data.get('amount')
        success = membership.add_payment(amount)
        return Response(
            {
                'success': success,
                'message': f"успешно добавлено {request.many} на вашу карту {membership.card_number}",
            }
        )

    @action(detail=False, methods=['post'], url_path='charge-by-card')
    def charge_by_card(self, request):
        card_number = request.data.get('card_number')
        amount_str = request.data.get('amount')

        if not card_number:
            return Response(
                {'error': 'Укажите номер карты'}, status=status.HTTP_400_BAD_REQUEST
            )
        if not amount_str:
            return Response(
                {'error': 'Укажите сумму'}, status=status.HTTP_400_BAD_REQUEST
            )

        try:
            amount = float(amount_str)
            if amount <= 0:
                return Response(
                    {'error': 'Сумма должна быть больше 0'},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        except (TypeError, ValueError):
            return Response(
                {'error': 'Сумма должна быть числом'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            membership = Membership.objects.get(card_number=card_number)
        except Membership.DoesNotExist:
            return Response(
                {'error': 'Карта не найдена'}, status=status.HTTP_404_NOT_FOUND
            )

        if (
            membership.user != request.user and not request.user.is_staff
        ):  # под вопросом todo
            return Response(
                {'error': 'Нет доступа к этой карте'}, status=status.HTTP_403_FORBIDDEN
            )

        success = membership.add_payment(amount)
        if success:
            return Response(
                {
                    'success': True,
                    'message': f"Успешно добавлено {amount} на карту {card_number}",
                }
            )
        return Response(
            {'error': 'Ошибка при пополнении'}, status=status.HTTP_400_BAD_REQUEST
        )

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def unfreeze(self, request, pk=None):
        membership = self.get_object()
        if membership.status != Membership.Status.FROZEN:
            return Response(
                {'error': 'Карта не заморожена'}, status=status.HTTP_400_BAD_REQUEST
            )
        membership.unfreeze()
        return Response({'status': 'Карта разморожена'})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def freeze(self, request, pk=None):
        membership = self.get_object()
        if membership.status == Membership.Status.FROZEN:
            return Response(
                {'error': 'Карта уже заморожена'}, status=status.HTTP_400_BAD_REQUEST
            )
        membership.freeze()
        return Response({'status': 'Карта разморожена'})


class VisitViewSet(viewsets.ModelViewSet):
    queryset = Visit.objects.all()
    serializer_class = VisitSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_staff:
            return Visit.objects.all()
        return Visit.objects.filter(membership__user=self.request.user)

    def perform_create(self, serializer):
        membership = serializer.validated_data['membership']
        if membership.user != self.request.user and not self.request.user.is_staff:
            raise serializers.ValidationError(
                "Вы можете регистрировать посещения только для своих карт."
            )
        membership.total_visits = membership.total_visits + 1
        membership.save(update_fields=['total_visits'])
        serializer.save()

    @action(detail=False, methods=['get'], url_path='today')
    def today_visits(self, request):
        today = timezone.now().date()
        visits = self.get_queryset().filter(visit_date__date=today)

        page = self.paginate_queryset(visits)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    @action(detail=False, methods=['get'], url_path='recent')
    def recent_visits(self, request):
        visits = self.get_queryset().order_by('-visit_date')[:10]
        serializer = self.get_serializer(visits, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='stats')
    def stats(self, request):
        qs = self.get_queryset()

        total = qs.count()
        week_ago = timezone.now() - timedelta(days=7)
        month_ago = timezone.now() - timedelta(days=30)

        weekly = qs.filter(visit_date__gte=week_ago).count()
        monthly = qs.filter(visit_date__gte=month_ago).count()

        return Response(
            {
                'total': total,
                'last_7_days': weekly,
                'last_30_days': monthly,
            }
        )

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def cancel(self, request, pk=None):
        visit = self.get_object()

        membership = visit.membership
        if membership.total_visits > 0:
            membership.total_visits -= 1
            membership.save(update_fields=['total_visits'])

        visit.delete()

        return Response({'status': 'Посещение отменено', 'visit_id': pk})
