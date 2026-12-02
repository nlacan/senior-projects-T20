from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from .serializers import ProgramSerializer

class programCatalogView(generics.RetrieveAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 

    def get_object(self):
        return self.request.user

class programCatalogView(generics.CreateAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 

    def get_object(self):
        return self.request.user