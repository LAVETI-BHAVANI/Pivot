from django.db import models
from django.conf import settings

class Message(models.Model):
    conversation = models.ForeignKey('Conversation', on_delete=models.CASCADE, related_name='messages', null=True)
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sent_messages')
    receiver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"From {self.sender.username} to {self.receiver.username} at {self.timestamp}"

class Conversation(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True, help_text="Name for group chats")
    is_group = models.BooleanField(default=False)
    participants = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name='conversations')
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        if self.is_group and self.name:
            return f"Group: {self.name}"
        return f"Conversation with {self.participants.count()} participants"

class Meeting(models.Model):
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('ACCEPTED', 'Accepted'),
        ('DECLINED', 'Declined'),
    ]

    host = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='hosted_meetings')
    guest = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='guest_meetings')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='')
    date_time = models.DateTimeField()
    meeting_link = models.CharField(max_length=255, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.meeting_link:
            import uuid
            code = str(uuid.uuid4())[:8]
            self.meeting_link = f"https://meet.jit.si/pivot-session-{code}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} between {self.host.username} and {self.guest.username} on {self.date_time}"
