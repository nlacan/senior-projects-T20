from rest_framework import serializers
from .models import StudyAbroadProgram, Scholarship, ScholarshipStatus, BudgetItem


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
            "description",
        ]

    def create(self, validated_data):
        return StudyAbroadProgram.objects.create(**validated_data)

class ScholarshipSerializer(serializers.ModelSerializer):
    # the logged-in student's own status for this scholarship, if they have one yet
    # (None means they haven't saved/applied to it at all)
    status = serializers.SerializerMethodField()

    class Meta:
        model = Scholarship
        fields = ["id", "name", "description", "amount", "deadline", "link", "program", "status"]

    def get_status(self, obj):
        request = self.context.get("request")
        if not request or not request.user.is_authenticated:
            return None
        status_row = obj.student_statuses.filter(student=request.user).first()
        return status_row.status if status_row else None


class ScholarshipStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = ScholarshipStatus
        fields = ["id", "scholarship", "status", "updated_at"]
        read_only_fields = ["id", "updated_at"]


class BudgetItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = BudgetItem
        fields = ["id", "label", "amount"]
