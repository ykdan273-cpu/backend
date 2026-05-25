from django.db import transaction

from .models import Booking, Workshop


def is_workshop_full(workshop: Workshop) -> bool:
    booked_count = workshop.bookings.count()
    return booked_count >= workshop.participants_limit


@transaction.atomic
def create_booking_for_user(*, user, workshop_id: int) -> Booking:
    workshop = Workshop.objects.select_for_update().get(pk=workshop_id)

    if is_workshop_full(workshop):
        raise ValueError("Workshop is already full.")

    if Booking.objects.filter(user=user, workshop=workshop).exists():
        raise ValueError("You already have a booking for this workshop.")

    return Booking.objects.create(
        user=user,
        workshop=workshop,
    )
