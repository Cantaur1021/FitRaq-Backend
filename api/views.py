"""
API views for the Fitraq backend.

POST /onboarding             — save user profile + onboarding answers
POST /generate-activity-plan — generate an AI activity plan via Gemini
POST /journeys               — save a completed journey/session
"""

import logging

from django.db import transaction
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from . import gemini
from .models import ActivityPlan, Journey, OnboardingResponse, UserProfile
from .serializers import (
    JourneyPayloadSerializer,
    OnboardingPayloadSerializer,
)

logger = logging.getLogger(__name__)


# ── POST /onboarding ────────────────────────────────────────────────


@api_view(["POST"])
@permission_classes([AllowAny])
def submit_onboarding(request):
    """
    Accept the onboarding payload, create a UserProfile and an
    OnboardingResponse, and return the new user_id.
    """
    serializer = OnboardingPayloadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    user_data = data["user"]
    onboarding_data = data["onboarding"]
    goal_branch = data.get("goal_branch", {})

    with transaction.atomic():
        user_profile = UserProfile.objects.create(
            name=user_data.get("name", "Guest"),
            age=user_data.get("age"),
            weight_kg=user_data.get("weight_kg"),
            height_cm=user_data.get("height_cm"),
            gender=user_data.get("gender"),
        )

        OnboardingResponse.objects.create(
            user=user_profile,
            goal=onboarding_data.get("goal"),
            days=onboarding_data.get("days"),
            movement=onboarding_data.get("movement"),
            level=onboarding_data.get("level"),
            challenge=onboarding_data.get("challenge"),
            # Branch fields from goal_branch dict
            weight_style=goal_branch.get("weight_style"),
            nutrition_support=goal_branch.get("nutrition_support"),
            fitness_style=goal_branch.get("fitness_style"),
            energy_focus=goal_branch.get("energy_focus"),
            endurance_focus=goal_branch.get("endurance_focus"),
            session_preference=goal_branch.get("session_preference"),
            routine_anchor=goal_branch.get("routine_anchor"),
            motivation_style=goal_branch.get("motivation_style"),
        )

    return Response(
        {"user_id": str(user_profile.id), "status": "ok"},
        status=status.HTTP_201_CREATED,
    )


# ── POST /generate-activity-plan ────────────────────────────────────


@api_view(["POST"])
@permission_classes([AllowAny])
def generate_activity_plan(request):
    """
    Build a Gemini prompt from the onboarding data, call Gemini,
    save the resulting plan, and return it.
    """
    serializer = OnboardingPayloadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    user_data = data["user"]
    onboarding_data = data["onboarding"]
    goal_branch = data.get("goal_branch", {})

    plan = gemini.generate_plan(user_data, onboarding_data, goal_branch)

    if plan is None:
        return Response(
            {"error": "Could not generate an activity plan. Check GEMINI_API_KEY."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )

    # Try to find the user to link the plan to
    user_profile = None
    try:
        # Look up the most recent user with this name (best-effort link)
        user_profile = (
            UserProfile.objects.filter(name=user_data.get("name", ""))
            .order_by("-created_at")
            .first()
        )
    except Exception:
        pass

    if user_profile:
        ActivityPlan.objects.create(
            user=user_profile,
            program_title=plan.get("program_title", ""),
            summary=plan.get("summary", ""),
            current_week=plan.get("current_week", 1),
            plan_json=plan.get("weeks", []),
            source_model=gemini.GEMINI_MODEL,
        )

    # Return the full plan so the frontend can render it immediately
    return Response({"plan": plan}, status=status.HTTP_200_OK)


# ── POST /journeys ──────────────────────────────────────────────────


@api_view(["POST"])
@permission_classes([AllowAny])
def submit_journey(request):
    """Save a completed journey from the app."""
    serializer = JourneyPayloadSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    journey_data = data["journey"]

    # Resolve user if user_id was provided
    user_profile = None
    raw_user_id = data.get("user_id")
    if raw_user_id:
        try:
            user_profile = UserProfile.objects.get(id=raw_user_id)
        except (UserProfile.DoesNotExist, Exception):
            pass

    journey = Journey.objects.create(
        user=user_profile,
        activity_type=journey_data["activity_type"],
        distance_km=journey_data["distance_km"],
        duration_seconds=journey_data["duration_seconds"],
        calories_estimated=journey_data["calories_estimated"],
        average_speed_kmh=journey_data["average_speed_kmh"],
        average_pace=journey_data.get("average_pace"),
        route_mode=journey_data.get("route_mode", "free"),
        route_points=[
            {"latitude": p["latitude"], "longitude": p["longitude"]}
            for p in journey_data.get("route_points", [])
        ],
        trail_id=journey_data.get("trail_id"),
        xp_earned=journey_data.get("xp_earned", 0),
        started_at=data["started_at"],
        ended_at=data["ended_at"],
    )

    return Response(
        {"journey_id": str(journey.id), "status": "ok"},
        status=status.HTTP_201_CREATED,
    )
