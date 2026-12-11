from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from rest_framework.decorators import action
from .serializers import UserSerializer, RegisterSerializer
from rest_framework import viewsets
from drf_spectacular.utils import extend_schema
from rest_framework_simplejwt.views import TokenObtainPairView
from drf_spectacular.utils import extend_schema, OpenApiResponse
from .serializers import MyTokenObtainPairSerializer



class UserViewSet(viewsets.ViewSet):
    serializer_class = RegisterSerializer

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
       
        serializer = RegisterSerializer(data=request.data)
      
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    
    
    @extend_schema(
        summary="Get Current User",
        description="Retrieve the details of the currently authenticated user.",
        request=UserSerializer,
        responses={
            
            200: UserSerializer,
            401: OpenApiResponse(description="Authentication credentials were not provided or are invalid.",
                                 ),
        },
        tags=["User"],
    )
    @action(detail = False, methods = ['get'], permission_classes = [permissions.IsAuthenticated])
    def me(self,request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)
    
 

 
 
    @extend_schema(
        summary="Update Current User",
        description="Update the details of the currently authenticated user. Only the fields provided in the request will be updated.",
        request=UserSerializer,
        responses={
            200: UserSerializer,
            400: OpenApiResponse(description="Invalid data provided."),
            401: OpenApiResponse(description="Authentication credentials were not provided or are invalid."),
        },
        tags=["User"],
    )
    @action(detail = False, methods = ['put'], permission_classes = [permissions.IsAuthenticated])
    def update_me(self,request):
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)







@extend_schema(
    summary="User Login",
    description="Authenticate with username and password to receive JWT access and refresh tokens.",
    request=MyTokenObtainPairSerializer,
    responses={
        200: OpenApiResponse(description="Login successful, returns access & refresh tokens"),
        401: OpenApiResponse(description="Invalid credentials"),
    },
    
    
)
class MyTokenObtainPairView(TokenObtainPairView):
    serializer_class = MyTokenObtainPairSerializer
