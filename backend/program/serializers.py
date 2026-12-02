from rest_framework import serializers
from .models import Program, Housing


class ProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = Program
        fields = "__all__"


class HousingSerializer(serializers.ModelSerializer):
    program_title = serializers.CharField(source="program.title", read_only=True)

    class Meta:
        model = Housing
        fields = [
            "id",
            "program",
            "program_title",
            "name",
            "housing_type",
            "availability",
            "cost",
            "billing_period",
            "description",
        ]