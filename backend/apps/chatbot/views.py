"""Class-based views for the chatbot application."""

from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class ChatbotView(LoginRequiredMixin, TemplateView):
    """Render the ArogyaConnect health assistant chat interface."""

    template_name = "chatbot/chat.html"
