from rest_framework import serializers
from .models import Event, Reservation

class EventSerializer(serializers.ModelSerializer):
    slots_remaining = serializers.ReadOnlyField()

    class Meta:
        model = Event
        fields = ['id', 'creator', 'title', 'description', 'start_time', 'end_time', 'capacity', 'slots_remaining']

class ReservationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reservation
        fields = ['id', 'user', 'event', 'timestamp']
