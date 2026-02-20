import json
from django.views import View
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.shortcuts import get_object_or_404
from django.contrib.auth import get_user_model
from django.db.models import Count
from .models import Resume

User = get_user_model()

def parse_json(request):
    try:
        return json.loads(request.body.decode()) if request.body else {}
    except:
        return None

@method_decorator(csrf_exempt, name='dispatch')
class ResumeListCreateAPI(View):
    def get(self, request):
        user_id = request.GET.get("user_id")
        qs = Resume.objects.all()
        if user_id:
            qs = qs.filter(user_id=user_id)

        if request.GET.get("include_counts") == "1":
            counts = Resume.objects.values("user_id").annotate(count=Count("id"))
            return JsonResponse({"success": True, "counts": list(counts)})

        return JsonResponse({"success": True, "results": [r.to_dict() for r in qs]})

    def post(self, request):
        data = parse_json(request)
        if data is None:
            return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

        if not data.get("user_id") or not data.get("title"):
            return JsonResponse({"success": False, "error": "user_id and title required"}, status=400)

        user = get_object_or_404(User, id=data["user_id"])

        resume = Resume.objects.create(
            user=user,
            title=data["title"],
            summary=data.get("summary", ""),
            skills=",".join(data["skills"]) if isinstance(data.get("skills"), list) else data.get("skills", ""),
            experience=data.get("experience", "")
        )
        return JsonResponse({"success": True, "resume": resume.to_dict()}, status=201)

@method_decorator(csrf_exempt, name='dispatch')
class ResumeDetailAPI(View):
    def get(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk)
        return JsonResponse({"success": True, "resume": resume.to_dict()})

    def put(self, request, pk):
        return self.update(request, pk, partial=False)

    def patch(self, request, pk):
        return self.update(request, pk, partial=True)

    def delete(self, request, pk):
        resume = get_object_or_404(Resume, pk=pk)
        resume.delete()
        return JsonResponse({"success": True, "message": "Deleted"})

    def update(self, request, pk, partial):
        data = parse_json(request)
        if data is None:
            return JsonResponse({"success": False, "error": "Invalid JSON"}, status=400)

        resume = get_object_or_404(Resume, pk=pk)
        updated = False

        for field in ["title", "summary", "skills", "experience"]:
            if field in data:
                value = data[field]
                if field == "skills" and isinstance(value, list):
                    value = ",".join(value)
                setattr(resume, field, value)
                updated = True

        if not updated and not partial:
            return JsonResponse({"success": False, "error": "No fields updated"}, status=400)

        resume.save()
        return JsonResponse({"success": True, "resume": resume.to_dict()})

from django.http import JsonResponse
from django.views import View

class IndexAPI(View):
    def get(self, request):
        return JsonResponse({
            "success": True,
            "message": "Resume API is running. See /api/resumes/ for endpoints."
        })
# myproject/urls.py
from django.contrib import admin
from django.urls import path, include
from core.views import IndexAPI

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', IndexAPI.as_view()),   # root returns JSON status
    path('', include('core.urls')),
]
