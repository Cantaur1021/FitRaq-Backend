from rest_framework import serializers

from .models import ActivityPlan, Journey, OnboardingResponse, UserProfile


# ── Nested input serializers for the onboarding payload ──────────────


class UserInputSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=120, default="Guest")
    age = serializers.IntegerField(required=False, allow_null=True)
    weight_kg = serializers.FloatField(required=False, allow_null=True)
    height_cm = serializers.FloatField(required=False, allow_null=True)
    gender = serializers.CharField(
        max_length=30, required=False, allow_null=True, allow_blank=True
    )


class OnboardingInputSerializer(serializers.Serializer):
    goal = serializers.CharField(required=False, allow_null=True)
    days = serializers.CharField(required=False, allow_null=True)
    movement = serializers.CharField(required=False, allow_null=True)
    level = serializers.CharField(required=False, allow_null=True)
    challenge = serializers.CharField(required=False, allow_null=True)


class OnboardingPayloadSerializer(serializers.Serializer):
    """Top-level serializer for POST /onboarding and POST /generate-activity-plan."""

    user = UserInputSerializer()
    onboarding = OnboardingInputSerializer()
    goal_branch = serializers.DictField(
        child=serializers.CharField(), required=False, default=dict
    )


# ── Journey input serializer ────────────────────────────────────────


class RoutePointSerializer(serializers.Serializer):
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()


class JourneyDataSerializer(serializers.Serializer):
    activity_type = serializers.CharField()
    distance_km = serializers.FloatField()
    duration_seconds = serializers.IntegerField()
    calories_estimated = serializers.IntegerField()
    average_speed_kmh = serializers.FloatField()
    average_pace = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )
    route_mode = serializers.ChoiceField(choices=["free", "trail"], default="free")
    route_points = RoutePointSerializer(many=True, required=False, default=list)
    trail_id = serializers.CharField(
        required=False, allow_null=True, allow_blank=True
    )
    xp_earned = serializers.IntegerField(default=0)


class JourneyPayloadSerializer(serializers.Serializer):
    """Top-level serializer for POST /journeys."""

    user_id = serializers.CharField(required=False, allow_null=True)
    started_at = serializers.DateTimeField()
    ended_at = serializers.DateTimeField()
    journey = JourneyDataSerializer()


# ── Read-only output serializers ─────────────────────────────────────


class ActivityPlanOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = ActivityPlan
        fields = [
            "id",
            "program_title",
            "summary",
            "current_week",
            "plan_json",
            "source_model",
            "created_at",
        ]
