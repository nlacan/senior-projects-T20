from rest_framework import serializers
from .models import StudyAbroadProgram


class ProgramSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudyAbroadProgram
        fields = [
            "id",
            "title",
            "host_country",
            "host_city",
            "university_name",
            "term",
            "tuition_cost",
            "application_deadline",
            "description",
        ]

    def create(self, validated_data):
        return StudyAbroadProgram.objects.create(**validated_data)