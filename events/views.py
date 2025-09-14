from django.shortcuts import render

from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from django.db import transaction
from .models import Event, Reservation
from .serializers import EventSerializer, ReservationSerializer
from drf_yasg.utils import swagger_auto_schema
from rest_framework.permissions import IsAuthenticated, IsAdminUser, BasePermission

class IsEventOrganizer(BasePermission):
    def has_permission(self, request, view):
        # Allow only admins to create events
        if view.action == 'create':
            return request.user and request.user.is_staff
        return True

@swagger_auto_schema(security=[{'Bearer': []}])
class EventViewSet(viewsets.ModelViewSet):
    queryset = Event.objects.all()
    serializer_class = EventSerializer
    #permission_classes = [permissions.IsAuthenticated]
    permission_classes = [IsAuthenticated, IsEventOrganizer]
    
 
    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    def get_queryset(self):
        return Event.objects.all()
    
  
    def update(self, request, *args, **kwargs):
        event = self.get_object()
        if event.creator != request.user:
            return Response({"error": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)


    def destroy(self, request, *args, **kwargs):
        event = self.get_object()
        if event.creator != request.user:
            return Response({"error": "Not allowed"}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        user = request.user
        event_id = request.data.get('event')
        
        try:
            event = Event.objects.get(id=event_id)
        except Event.DoesNotExist:
            return Response({"error": "Event not found"}, status=status.HTTP_404_NOT_FOUND)

        if event.creator == user:
            return Response({"error": "Cannot reserve own event"}, status=status.HTTP_400_BAD_REQUEST)

        if event.slots_remaining() <= 0:
            return Response({"error": "Event is full"}, status=status.HTTP_400_BAD_REQUEST)

        if Reservation.objects.filter(user=user, event=event).exists():
            return Response({"error": "Already reserved"}, status=status.HTTP_400_BAD_REQUEST)

        with transaction.atomic():
            event = Event.objects.select_for_update().get(id=event.id)
            if event.slots_remaining() <= 0:
                return Response({"error": "Event is full"}, status=status.HTTP_400_BAD_REQUEST)
            reservation = Reservation.objects.create(user=user, event=event)
            serializer = self.get_serializer(reservation)
            return Response(serializer.data, status=status.HTTP_201_CREATED)



