from django.shortcuts import render
from rest_framework import viewsets
from .models import Product
from .serializers import ProductSerializer

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    queryset# products/views.py
from rest_framework import viewsets, filters
from rest_framework.permissions import AllowAny, IsAdminUser
from django_filters.rest_framework import DjangoFilterBackend
from .models import Product, ProductVariant, Category, Brand
from .serializers import (
    ProductListSerializer, ProductDetailSerializer,
    ProductVariantSerializer, CategorySerializer, BrandSerializer
)

class ProductViewSet(viewsets.ReadOnlyModelViewSet):
    """
    List and retrieve products.
    """
    queryset = Product.objects.filter(active=True).prefetch_related('variants', 'categories', 'brand')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['brand__name', 'categories__slug']
    search_fields = ['name', 'description', 'brand__name']
    ordering_fields = ['created_at', 'name']

    def get_serializer_class(self):
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer

class ProductVariantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = ProductVariant.objects.filter(active=True).select_related('product')
    serializer_class = ProductVariantSerializer
    permission_classes = [AllowAny]

class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [AllowAny]

class BrandViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Brand.objects.all()
    serializer_class = BrandSerializer
    permission_classes = [AllowAny]
