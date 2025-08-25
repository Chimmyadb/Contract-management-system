from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework import status
from .models import *
from .serializers import *
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.contrib.auth import get_user_model,authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.mail import send_mail
from django.utils.crypto import get_random_string

User= get_user_model()
reset_tokens={}

@api_view(["POST"])
def forgot_password(request):
    email = request.data.get("email")
    try:
        user = User.objects.get(email=email)
        token = get_random_string(32)
        reset_tokens[token] = user.username

        reset_link = f"http://localhost:3000/reset-password/{token}"
        send_mail(
            "Password Reset Request",
            f"Click this link to reset your password: {reset_link}",
            "noreply@system.com",
            [email],
            fail_silently=False,
        )
        return Response({"message": "Password reset link sent to your email."})
    except User.DoesNotExist:
        return Response({"error": "User with this email does not exist."}, status=404)


@api_view(["POST"])
def reset_password(request):
    token = request.data.get("token")
    new_password = request.data.get("password")

    if token in reset_tokens:
        username = reset_tokens[token]
        user = User.objects.get(username=username)
        user.set_password(new_password)
        user.save()
        del reset_tokens[token]
        return Response({"message": "Password reset successful!"})
    return Response({"error": "Invalid or expired token"}, status=400)


# Auth View
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Register user => returns user info + JWT tokens
    """
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response({
            'user': UserSerializer(user).data,
            'refresh': str(refresh),
            'access': str(refresh.access_token)
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------- Login ----------------
@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):
    """
    Login existing user and return JWT tokens
    """
    username = request.data.get('username')
    password = request.data.get('password')

    if not username or not password:
        return Response({'error': 'Username and password required'}, status=status.HTTP_400_BAD_REQUEST)

    user = authenticate(username=username, password=password)
    if user is None:
        return Response({'error': 'Invalid username or password'}, status=status.HTTP_401_UNAUTHORIZED)

    refresh = RefreshToken.for_user(user)
    return Response({
        'refresh': str(refresh),
        'access': str(refresh.access_token),
        'user': {
            'id': user.id,
            'username': user.username,
            'email': user.email,
            'role': getattr(user, 'role', None),
        }
    }, status=status.HTTP_200_OK)
    
    

@api_view(['GET'])
def contracts_count(request):
    return Response({"count": Contract.objects.count()})

@api_view(['GET'])
def users_count(request):
    return Response({"count": User.objects.count()})



def generic_api(model_class, serializer_class):
    # View for list + create
    @api_view(['GET', 'POST'])
    @permission_classes([IsAuthenticated])
    def manage_view(request):
        if request.method == 'GET':
            objects = model_class.objects.all()
            serializer = serializer_class(objects, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        elif request.method == 'POST':
            serializer = serializer_class(data=request.data, context={'request': request})
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # View for retrieve + update + delete
    @api_view(['GET', 'PUT', 'DELETE'])
    @permission_classes([IsAuthenticated])
    def manage_detail_view(request, pk):
        try:
            obj = model_class.objects.get(pk=pk)
        except model_class.DoesNotExist:
            return Response(status=status.HTTP_404_NOT_FOUND)

        if request.method == 'GET':
            serializer = serializer_class(obj)
            return Response(serializer.data, status=status.HTTP_200_OK)

        elif request.method == 'PUT':
            serializer = serializer_class(obj, data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        elif request.method == 'DELETE':
            obj.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        
    return manage_view, manage_detail_view

# ---------------- Instantiate CRUD endpoints ----------------
manage_users_list, manage_users_detail = generic_api(User, UserSerializer)
manage_contracts_list, manage_contracts_detail = generic_api(Contract, ContractSerializer)
manage_notifications_list, manage_notifications_detail = generic_api(Notification, NotificationSerializer)
manage_reports_list, manage_reports_detail = generic_api(Report, ReportSerializer)
