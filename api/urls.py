from django.urls import path

from . import views

urlpatterns = [
    path("onboarding", views.submit_onboarding, name="submit-onboarding"),
    path("generate-activity-plan", views.generate_activity_plan, name="generate-activity-plan"),
    path("journeys", views.submit_journey, name="submit-journey"),
]
