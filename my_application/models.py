from django.db import models
from django.contrib.auth.models import User
from django.conf import settings

class my_application(models.Model):

    STATUS_CHOICES = [
        ('New', 'New'),
        ('Contacted', 'Contacted'),
        ('Interested', 'Interested'),
        ('Converted', 'Converted'),
        ('Lost', 'Lost'),
    ]

    PRIORITY_CHOICES = [
        ('Low', 'Low'),
        ('Medium', 'Medium'),
        ('High', 'High'),
    ]

    SOURCE_CHOICES = [
        ('Website', 'Website'),
        ('Social Media', 'Social Media'),
        ('Referral', 'Referral'),
        ('Advertisement', 'Advertisement'),
        ('Other', 'Other'),
    ]

    name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    company = models.CharField(max_length=150, blank=True)

    source = models.CharField(
        max_length=30,
        choices=SOURCE_CHOICES,
        default='Website'
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='New'
    )

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default='Medium'
    )

    follow_up_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='leads',
        null=True,
        blank=True
    )

    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_smartlead_leads'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.name

    @property
    def lead_score(self):
        score = 0

        if self.priority == 'High':
            score += 30
        elif self.priority == 'Medium':
            score += 20
        else:
            score += 10

        if self.status == 'Interested':
            score += 30
        elif self.status == 'Contacted':
            score += 15
        elif self.status == 'Converted':
            score += 40

        if self.company:
            score += 10

        if self.follow_up_date:
            score += 10

        return min(score, 100)


class Activity(models.Model):

    lead = models.ForeignKey(
        my_application,
        on_delete=models.CASCADE,
        related_name='activities'
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    action = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.action} - {self.lead.name}"


# Follow-up Reminder Model
class FollowUp(models.Model):

    lead = models.ForeignKey(
        my_application,
        on_delete=models.CASCADE,
        related_name='followups'
    )

    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='created_followups'
    )

    follow_up_date = models.DateTimeField()

    notes = models.TextField(blank=True)

    is_completed = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['follow_up_date']

    def __str__(self):
        return f"Follow-up - {self.lead.name}"

    
class UserProfile(models.Model):

    AVATAR_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='smartlead_profile'
    )

    avatar = models.CharField(
        max_length=10,
        choices=AVATAR_CHOICES,
        default='male'
    )

    def __str__(self):
        return self.user.username
