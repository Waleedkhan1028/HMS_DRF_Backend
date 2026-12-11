from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status
from rest_framework import generics
from django.shortcuts import get_object_or_404
from .models import Doctor
from .serializers import DoctorSerializer
from rest_framework import filters

from django.utils.decorators import method_decorator
from django.views.decorators.cache import cache_page
from django_filters.rest_framework import DjangoFilterBackend


class DoctorListView(generics.ListAPIView):
    queryset = Doctor.objects.all()
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DoctorSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['specialization']
    
    # filter_backends = [filters.SearchFilter]
    # search_fields = ['specialization']

  
    

class DoctorDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = DoctorSerializer

    

    def get(self, request, pk):
        doctor = get_object_or_404(Doctor, pk=pk)
        serializer = DoctorSerializer(doctor)
        return Response(serializer.data)

    def put(self, request, pk):
        doctor = get_object_or_404(Doctor, pk=pk)
        
       
        if request.user != doctor.user and request.user.role != 'ADMIN':
            return Response({"error": "You cannot edit someone else's profile"}, status=status.HTTP_403_FORBIDDEN)
            
        serializer = DoctorSerializer(doctor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





