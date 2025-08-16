from rest_framework import serializers
from .models import Category, Product, ProductImage, ProductReview

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'image', 'parent']

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image', 'alt_text', 'is_featured']

class ProductReviewSerializer(serializers.ModelSerializer):
    user_email = serializers.SerializerMethodField()
    
    class Meta:
        model = ProductReview
        fields = ['id', 'user', 'user_email', 'rating', 'comment', 'created_at']
        read_only_fields = ['user']
    
    def get_user_email(self, obj):
        return obj.user.email

class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.SerializerMethodField()
    images = ProductImageSerializer(many=True, read_only=True)
    reviews = ProductReviewSerializer(many=True, read_only=True)
    average_rating = serializers.SerializerMethodField()
    
    class Meta:
        model = Product
        fields = [
            'id', 'name', 'slug', 'description', 'price', 'discount_price',
            'discount_percentage', 'stock', 'is_available', 'category', 'category_name',
            'image', 'images', 'reviews', 'average_rating', 'created_at'
        ]
    
    def get_category_name(self, obj):
        return obj.category.name
    
    def get_average_rating(self, obj):
        reviews = obj.reviews.all()
        if reviews:
            return sum(review.rating for review in reviews) / len(reviews)
        return 0

class ProductCreateUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = [
            'name', 'slug', 'description', 'price', 'discount_price',
            'stock', 'is_available', 'category', 'image'
        ]

class ProductReviewCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductReview
        fields = ['product', 'rating', 'comment']
    
    def create(self, validated_data):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("You must be authenticated to review a product.")
            
        user = request.user
        product = validated_data['product']
        
        # Check if user already reviewed this product
        existing_review = ProductReview.objects.filter(user=user, product=product).first()
        if existing_review:
            raise serializers.ValidationError("You have already reviewed this product.")
        
        review = ProductReview.objects.create(
            user=user,
            **validated_data
        )
        return review