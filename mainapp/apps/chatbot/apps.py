"""Application configuration for chatbot app."""

from django.apps import AppConfig


class ChatbotConfig(AppConfig):
    """AppConfig for chatbot."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.chatbot"
    label = "chatbot"
    verbose_name = "Chatbot"
