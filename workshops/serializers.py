from django.contrib.auth import authenticate, get_user_model
from rest_framework import serializers

from .models import Booking, Workshop
from .roles import get_user_role
from .services import create_booking_for_user

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=4)
    role = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "role", "password"]

    def create(self, validated_data):
        user = User(
            username=validated_data["username"],
        )
        user.set_password(validated_data["password"])
        user.save()
        return user

    def get_role(self, obj):
        return get_user_role(obj)


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(username=attrs["username"], password=attrs["password"])
        if not user:
            raise serializers.ValidationError("Invalid username or password.")
        if not user.is_active:
            raise serializers.ValidationError("User is inactive.")
        attrs["user"] = user
        return attrs


class WorkshopSerializer(serializers.ModelSerializer):
    booked_count = serializers.SerializerMethodField()
    available_slots = serializers.SerializerMethodField()

    class Meta:
        model = Workshop
        fields = [
            "id",
            "title",
            "duration_minutes",
            "participants_limit",
            "booked_count",
            "available_slots",
            "created_by",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_by", "created_at", "updated_at", "booked_count", "available_slots"]

    def get_booked_count(self, obj):
        if hasattr(obj, "booked_count"):
            return obj.booked_count
        return obj.bookings.count()

    def get_available_slots(self, obj):
        return max(obj.participants_limit - self.get_booked_count(obj), 0)


class BookingSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    workshop_title = serializers.CharField(source="workshop.title", read_only=True)
    workshop_duration_minutes = serializers.IntegerField(source="workshop.duration_minutes", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "user",
            "workshop",
            "workshop_title",
            "workshop_duration_minutes",
            "created_at",
        ]
        read_only_fields = ["id", "user", "created_at"]

    def create(self, validated_data):
        request = self.context["request"]
        workshop = validated_data["workshop"]
        try:
            return create_booking_for_user(
                user=request.user,
                workshop_id=workshop.id,
            )
        except ValueError as exc:
            raise serializers.ValidationError({"detail": str(exc)}) from exc
