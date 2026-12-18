from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from account.models import StudentProfile


class FavoriteProgramMedicalView(LoginRequiredMixin, TemplateView):
    template_name = "medicalPlanner/favorite_medical_planner.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile = (
            StudentProfile.objects.select_related("favorite_program")
            .filter(user=self.request.user)
            .first()
        )

        favorite = profile.favorite_program if profile else None
        context["profile"] = profile
        context["favorite_program"] = favorite
        context["medical_info"] = (
            getattr(favorite, "medical_info", None) if favorite else None
        )
        return context