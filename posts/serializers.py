from rest_framework import serializers
from .models import Post

#Writing the Actual serializer

class PostSerializer(serializers.ModelSerializer):
    class Meta:
        model = Post
        fields = '__all__'