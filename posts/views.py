from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Post
from .serializers import PostSerializer

# Create your views here.
class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.all()
    serializer_class = PostSerializer

    @action(detail=True, methods=['post'])
    def publish(self, request, pk=None):
        post = self.get_object()
        post.status = 'published'
        post.save()
        return Response(PostSerializer(post).data)
    
    @action(detail=True, methods=['post'])
    def schedule(self, request, pk=None):
        post = self.get_object()
        post.status = 'schedule'
        post.save()
        return Response(PostSerializer(post).data)
    
    @action(detail=False, methods=['get'])
    def filter_by_status(self, request):
        posts = Post.objects.filter(status=request.query_params.get('status', 'draft'))
        return Response(PostSerializer(posts, many=True).data)