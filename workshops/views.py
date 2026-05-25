from django.db.models import Count
from django.views.generic import TemplateView
from rest_framework import generics, permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Booking, Workshop
from .permissions import IsAdminOrOwner, IsAdminOrReadOnly
from .roles import get_user_role, has_admin_role
from .serializers import BookingSerializer, LoginSerializer, RegisterSerializer, WorkshopSerializer


class FrontendAppView(TemplateView):
    template_name = "index.html"


class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        return Response(
            {
                "id": user.id,
                "username": user.username,
                "role": get_user_role(user),
                "is_admin": has_admin_role(user),
            }
        )


class WorkshopViewSet(viewsets.ModelViewSet):
    serializer_class = WorkshopSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        return Workshop.objects.select_related("created_by").annotate(booked_count=Count("bookings"))

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class BookingViewSet(viewsets.ModelViewSet):
    serializer_class = BookingSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrOwner]

    def get_queryset(self):
        queryset = Booking.objects.select_related("user", "workshop")
        if has_admin_role(self.request.user):
            return queryset
        return queryset.filter(user=self.request.user)
