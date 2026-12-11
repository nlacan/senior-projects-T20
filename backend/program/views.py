from rest_framework.permissions import IsAuthenticated
from rest_framework import generics
from django.db.models import Q
from .serializers import ProgramSerializer, ScholarshipSerializer, ScholarshipStatusSerializer, BudgetItemSerializer
from .models import StudyAbroadProgram, Scholarship, ScholarshipStatus, BudgetItem
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from .utili import fetch_weather

class programGetCatalogView(generics.ListAPIView):
    queryset = StudyAbroadProgram.objects.all()
    serializer_class = ProgramSerializer

class programAddCatalogView(generics.CreateAPIView):
    serializer_class = ProgramSerializer
    permission_classes = [IsAuthenticated] 

    def get_object(self):
        return self.request.user



class ProgramWeatherView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        program = None

        if pk is not None:
            program = get_object_or_404(StudyAbroadProgram, pk=pk)
            city = program.host_city
            country = program.host_country
            lookup_location = f"{city}, {country}"
        else:
            location = request.query_params.get("location")
            if not location:
                return Response(
                    {"error": "Provide a program ID or a 'location' query parameter."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            parts = [part.strip() for part in location.split(",", 1)]
            city = parts[0]
            country = parts[1] if len(parts) > 1 else ""

            program = StudyAbroadProgram.objects.filter(
                host_city__iexact=city
            ).first()
            if not program:
                return Response(
                    {"error": f"No study abroad program found for '{location}'."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            city = program.host_city
            country = program.host_country
            lookup_location = f"{city}, {country}"

        weather_data = fetch_weather(lookup_location)

        if not weather_data:
            return Response(
                {"error": f"Could not find weather for '{lookup_location}'."},
                status=status.HTTP_404_NOT_FOUND,
            )

        payload = {
            "program_id": program.id if program else None,
            "city": city,
            "country": country,
            "temperature": weather_data.get("temperature"),
            "feels_like": weather_data.get(
                "feels_like", weather_data.get("temperature")
            ),
            "unit": weather_data.get("unit", "F"),
            "humidity": weather_data.get("humidity"),
            "wind_speed": weather_data.get(
                "wind_speed", weather_data.get("windspeed")
            ),
        }

        return Response(payload, status=status.HTTP_200_OK)

class ProgramScholarshipsView(generics.ListAPIView):
    # returns scholarships tied to this specific program, PLUS standalone
    # scholarships (program=null) that are open to anyone regardless of program
    permission_classes = [IsAuthenticated]
    serializer_class = ScholarshipSerializer

    def get_queryset(self):
        pk = self.kwargs["pk"]
        return Scholarship.objects.filter(Q(program_id=pk) | Q(program__isnull=True))

    def get_serializer_context(self):
        return {"request": self.request}


class ProgramBudgetView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BudgetItemSerializer

    def get_queryset(self):
        return BudgetItem.objects.filter(program_id=self.kwargs["pk"])


class ScholarshipStatusView(APIView):
    # create-or-update the logged-in student's status for one scholarship
    # (saving, applying, marking rejected/received are all the same action:
    # set/overwrite this student's one status row for that scholarship)
    permission_classes = [IsAuthenticated]

    def put(self, request, pk=None):
        scholarship = get_object_or_404(Scholarship, pk=pk)
        new_status = request.data.get("status")

        valid_statuses = [choice[0] for choice in ScholarshipStatus.Status.choices]
        if new_status not in valid_statuses:
            return Response(
                {"error": f"status must be one of {valid_statuses}"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        status_row, _ = ScholarshipStatus.objects.update_or_create(
            student=request.user,
            scholarship=scholarship,
            defaults={"status": new_status},
        )
        return Response(ScholarshipStatusSerializer(status_row).data, status=status.HTTP_200_OK)

    def delete(self, request, pk=None):
        # "unsave", just delete the status row entirely so it drops out of Saved
        ScholarshipStatus.objects.filter(student=request.user, scholarship_id=pk).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class ProgramCompareView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        #get the IDS of the two selected programs
        first = request.query_params.get("first")
        second = request.query_params.get("second")

        #this should validate program IDs
        try:
            first_id = int(first)
            second_id = int(second)
        except (ValueError, TypeError):
            return Response(
                {"error": "please select two vaild programs."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        #make sure the IDs are within a vaild range 
        if not(0< first_id<= 2**63 -1 and
               0<second_id <= 2**63-1):
            return Response({"error":"Invalid program ID."},status =status.HTTP_400_BAD_REQUEST)

        #prevent comparing the same program 
        if first_id == second_id:
            return Response({"error":"please select two diffrent programs"},status =status.HTTP_400_BAD_REQUEST)

        #retrieve both programs form the database
        programs = StudyAbroadProgram.objects.in_bulk(
            [first_id, second_id]
        )
        #check if both programs exist 
        if first_id not in programs or second_id not in programs:
            return Response(
                {"error":"one or both programs were not found"},
                status = status.HTTP_404_NOT_FOUND
            )

        #serialize both programs
        first_data= ProgramSerializer(programs[first_id]).data
        second_data = ProgramSerializer(programs[second_id]).data


        #return the program information to the frontend 
        return Response({
            "first_program": first_data,
            "second_program": second_data
        },status=status.HTTP_200_OK
        )
        