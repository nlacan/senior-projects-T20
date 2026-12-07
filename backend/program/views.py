from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import StudyAbroadProgram
from .serializers import ProgramSerializer


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def programCatalogView(request):

    #gets all the programs stored in the database
    programs = StudyAbroadProgram.objects.all()

    #converts the programs into json for the frontend
    serializer = ProgramSerializer(programs, many=True)

    #returns all the programs
    return Response(serializer.data)