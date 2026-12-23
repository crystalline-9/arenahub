from django.views.generic import TemplateView

from .models import Facility


class DesignSystemView(TemplateView):
    template_name = 'design_system.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context['facilities'] = (
            Facility.objects
            .filter(is_active=True)
            .select_related('sport')
        )

        return context

class HomeView(TemplateView):
    template_name = "home.html"