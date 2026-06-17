from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.models import User

from .models import Follow
from .serializers import FollowSerializer


class FollowToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, username):
        try:
            target_user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if target_user == request.user:
            return Response(
                {"detail": "You cannot follow yourself."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        follow, created = Follow.objects.get_or_create(
            follower=request.user,
            following=target_user,
        )
        if not created:
            follow.delete()
            return Response(
                {"detail": f"Unfollowed {username}.", "following": False},
                status=status.HTTP_200_OK,
            )
        return Response(
            {"detail": f"Following {username}.", "following": True},
            status=status.HTTP_201_CREATED,
        )


class FollowersListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, username):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        follows = Follow.objects.filter(following=user).select_related('follower')
        serializer = FollowSerializer(follows, many=True)
        return Response(serializer.data)


class FollowingListView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, username):
        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            return Response(
                {"detail": "User not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        follows = Follow.objects.filter(follower=user).select_related('following')
        serializer = FollowSerializer(follows, many=True)
        return Response(serializer.data)


class IsFollowingView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, username):
        is_following = Follow.objects.filter(
            follower=request.user,
            following__username=username,
        ).exists()
        return Response({"is_following": is_following})
