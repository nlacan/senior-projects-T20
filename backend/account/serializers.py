from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import StudentProfile
from program.models import StudyAbroadProgram

# Serializer to covert JSON to Python, Python to JSON
# Dynamically fetches  custom User model ('account.User')
User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ('id', 'email', 'password', 'first_name', 'last_name')

    def create(self, validated_data):
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user

class StudentProfileSerializer(serializers.ModelSerializer):
    first_name = serializers.CharField(max_length=150, required=False)
    last_name = serializers.CharField(max_length=150, required=False)
    selected_program_id = serializers.PrimaryKeyRelatedField(
        source="selected_program",
        queryset=StudyAbroadProgram.objects.all(),
        required=False,
        allow_null=True,
    )
    preferences = serializers.JSONField(required=False, allow_null=True)

    class Meta:
        model = StudentProfile
        fields = [
            "id",
            "first_name",
            "last_name",
            "major",
            "selected_program_id",
            "preferences",
        ]
        read_only_fields = ["id"]

    def _sync_user(self, validated_data, instance=None):

        user = validated_data.get("user")        

        if user is None:
            user = instance.user if instance is not None else self.context["request"].user

        # Student profile doesn't need this user does
        first_name = validated_data.pop("first_name", None)
        last_name = validated_data.pop("last_name", None)

        updated_fields = []
        if first_name is not None:
            user.first_name = first_name
            updated_fields.append("first_name")
        if last_name is not None:
            user.last_name = last_name
            updated_fields.append("last_name")

        if updated_fields:
            user.save(update_fields=updated_fields)

        return user

    def create(self, validated_data):
        user = self._sync_user(validated_data)
        if validated_data.get("preferences") is None:
            validated_data.pop("preferences", None)
        return StudentProfile.objects.create(**validated_data)

    def update(self, instance, validated_data):
        self._sync_user(validated_data, instance=instance)
        if validated_data.get("preferences") is None:
            validated_data.pop("preferences", None)
        return super().update(instance, validated_data)

    ## Override to pick up user first and last name values
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["first_name"] = instance.user.first_name
        data["last_name"] = instance.user.last_name
        return data