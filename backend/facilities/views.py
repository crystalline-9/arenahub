from django.views.generic import ListView, TemplateView

from .models import Facility, Sport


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

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["featured_facilities"] = (
            Facility.objects
            .filter(is_active=True)
            .select_related("sport")
            .order_by("name")[:3]
        )

        return context

class FacilityListView(ListView):
    model = Facility
    template_name = "facilities/facility_list.html"
    context_object_name = "facilities"

    def get_queryset(self):
        queryset = (
            Facility.objects
            .filter(is_active=True)
            .select_related("sport")
            .order_by("name")
        )

        selected_sport = self.request.GET.get("sport", "")

        if selected_sport:
            queryset = queryset.filter(sport__name=selected_sport)

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        context["sports"] = (
            Sport.objects
            .filter(facilities__is_active=True)
            .distinct()
            .order_by("name")
        )

        context["selected_sport"] = self.request.GET.get("sport", "")

        return context