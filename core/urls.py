from django.urls import path
from .views import ResumeListCreateAPI, ResumeDetailAPI

urlpatterns = [
    path('api/resumes/', ResumeListCreateAPI.as_view()),
    path('api/resumes/<int:pk>/', ResumeDetailAPI.as_view()),
]
