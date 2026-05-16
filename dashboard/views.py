from django.views.generic import TemplateView


class IndexView(TemplateView):
    template_name = "dashboard/index.html"


class LoginView(TemplateView):
    template_name = "dashboard/login.html"
