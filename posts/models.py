from django.db import models


# Create your models here.
STATUS_CHOICES = [
    
      ('published',  'Published'),  
      ('schedule' , 'Scheduled'),
      ('draft' , 'Draft'),    
]

Platform = [
    
    ('instagram' , 'Instagram'),
    ('linkedin'  , 'LinkedIn'),
    ('facebook'  , 'Facebook'),
    
]

class Post(models.Model):
    content = models.TextField()
    scheduled_at = models.DateTimeField()
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='published')
    created_at = models.DateTimeField(auto_now_add=True)
    platform = models.CharField(max_length=30, choices=Platform, default='linkedin')
    
