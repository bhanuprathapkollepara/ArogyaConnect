"""Tests for the chatbot application views."""

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class ChatbotViewTests(TestCase):
    """Test access control and rendering of ChatbotView."""

    def test_chatbot_requires_login(self):
        response = self.client.get(reverse("chatbot:chat"))
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('chatbot:chat')}",
        )

    def test_chatbot_loads_for_authenticated_user(self):
        user = get_user_model().objects.create_user(
            username="chat_user",
            email="chat@example.com",
            password="StrongPassword!2026",
        )
        self.client.force_login(user)
        response = self.client.get(reverse("chatbot:chat"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "chatbot/chat.html")
