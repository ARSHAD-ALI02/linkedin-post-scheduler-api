from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import responses
from .models import Post
from .serializers import PostSerializer

# Create your views here.
