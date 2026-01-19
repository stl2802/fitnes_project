from rest_framework import serializers

from .models import Membership, Visit


class VisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Visit
        fields = '__all__'
        read_only_fields = ['visit_date']


class MembershipSerializer(serializers.ModelSerializer):
    visits = VisitSerializer(many=True, read_only=True)

    remaining_days = serializers.ReadOnlyField(source='get_remaining_days')
    is_unlimited = serializers.ReadOnlyField()

    get_status_display = serializers.CharField(read_only=True)
    get_type_display = serializers.CharField(read_only=True)

    class Meta:
        model = Membership
        fields = '__all__'
        read_only_fields = ['card_number', 'created', 'updated', 'last_charge_date']

    def validate(self, data):
        issue_date = data.get('issue_date')
        expiry_date = data.get('expiry_date')

        if issue_date and expiry_date and expiry_date < issue_date:
            raise serializers.ValidationError(
                {"expiry_date": "Дата окончания должна быть не раньше даты выдачи."}
            )

        return data

    def validate_balance(self, value):
        if value < -1000:
            raise serializers.ValidationError("Баланс не может быть менее -1000 руб.")
        return value
