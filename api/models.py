import uuid

from django.db import models


class UserProfile(models.Model):
    """Basic profile fields collected on the first onboarding screen."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120, default="Guest")
    age = models.PositiveIntegerField(null=True, blank=True)
    weight_kg = models.FloatField(null=True, blank=True)
    height_cm = models.FloatField(null=True, blank=True)
    gender = models.CharField(max_length=30, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.id})"


class OnboardingResponse(models.Model):
    """Stores questionnaire answers after the basic profile screen."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="onboarding_responses",
    )

    # Core fields (always present)
    goal = models.CharField(max_length=60, null=True, blank=True)
    days = models.CharField(max_length=30, null=True, blank=True)
    movement = models.CharField(max_length=30, null=True, blank=True)
    level = models.CharField(max_length=30, null=True, blank=True)
    challenge = models.CharField(max_length=60, null=True, blank=True)

    # Branch fields (populated depending on selected goal)
    weight_style = models.CharField(max_length=60, null=True, blank=True)
    nutrition_support = models.CharField(max_length=60, null=True, blank=True)
    fitness_style = models.CharField(max_length=60, null=True, blank=True)
    energy_focus = models.CharField(max_length=60, null=True, blank=True)
    endurance_focus = models.CharField(max_length=60, null=True, blank=True)
    session_preference = models.CharField(max_length=60, null=True, blank=True)
    routine_anchor = models.CharField(max_length=60, null=True, blank=True)
    motivation_style = models.CharField(max_length=60, null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Onboarding for {self.user.name} – {self.goal}"


class ActivityPlan(models.Model):
    """Stores a Gemini-generated structured activity plan."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name="activity_plans",
    )
    program_title = models.CharField(max_length=200, blank=True, default="")
    summary = models.TextField(blank=True, default="")
    current_week = models.PositiveIntegerField(default=1)
    plan_json = models.JSONField(default=dict)
    source_model = models.CharField(max_length=60, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.program_title} for {self.user.name}"


class Journey(models.Model):
    """Stores a completed journey / activity session."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        related_name="journeys",
        null=True,
        blank=True,
    )
    activity_type = models.CharField(max_length=60)
    distance_km = models.FloatField(default=0)
    duration_seconds = models.IntegerField(default=0)
    calories_estimated = models.IntegerField(default=0)
    average_speed_kmh = models.FloatField(default=0)
    average_pace = models.CharField(max_length=20, null=True, blank=True)
    route_mode = models.CharField(max_length=10, default="free")
    route_points = models.JSONField(default=list)
    trail_id = models.CharField(max_length=120, null=True, blank=True)
    xp_earned = models.IntegerField(default=0)
    started_at = models.DateTimeField()
    ended_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.activity_type} – {self.distance_km}km"
