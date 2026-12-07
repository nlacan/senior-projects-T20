from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import StudentProfile
from program.models import StudyAbroadProgram
from program.serializers import ProgramSerializer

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
    favorite_program = serializers.PrimaryKeyRelatedField(
            queryset=StudyAbroadProgram.objects.all(),
            required=False,
            allow_null=True,
        )
    wishlist_programs = serializers.PrimaryKeyRelatedField(
        queryset=StudyAbroadProgram.objects.all(),
        many=True,
        required=False,
    )
    preferences = serializers.JSONField(required=False, allow_null=True)

    class Meta:
        model = StudentProfile
        fields = [
            "id",
            "first_name",
            "last_name",
            "major",
            "favorite_program",
            "wishlist_programs",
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

        if "preferences" in validated_data and validated_data["preferences"] is None:
            validated_data["preferences"] = {}
            
        wishlist = validated_data.pop("wishlist_programs", None)

        profile = StudentProfile.objects.create(**validated_data)
        if wishlist is not None:
            profile.wishlist_programs.set(wishlist)
        return profile
    
    def update(self, instance, validated_data):
        self._sync_user(validated_data, instance=instance)
        if "preferences" in validated_data and validated_data["preferences"] is None:
                validated_data["preferences"] = {}
        return super().update(instance, validated_data)

    ## Override to pick up user first and last name values
    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["first_name"] = instance.user.first_name
        data["last_name"] = instance.user.last_name
        data["favorite_program"] = (
            ProgramSerializer(instance.favorite_program).data
            if instance.favorite_program
            else None
        )
        data["wishlist_programs"] = ProgramSerializer(
            instance.wishlist_programs.all(), many=True
        ).data
        return data