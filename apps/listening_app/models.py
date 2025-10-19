from django.db import models
from django.utils import timezone

LEVEL_CHOICES = [(i, f"Level {i}") for i in range(1, 11)]

class Listening(models.Model):
    title = models.CharField(max_length=200)
    level = models.IntegerField(choices=LEVEL_CHOICES, default=1)
    audio_file = models.FileField(upload_to="listenings/", blank=True, null=True)
    telegram_file_id = models.CharField(max_length=200, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["level", "title"]
        verbose_name = "Listening"
        verbose_name_plural = "Listenings"

    def __str__(self):
        return f"[L{self.level}] {self.title}"
