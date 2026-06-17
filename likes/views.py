from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from posts.models import Post

from .models import Like
from .serializers import LikeSerializer


class LikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, post_id):
        try:
            post = Post.objects.get(pk=post_id)
        except Post.DoesNotExist:
            return Response(
                {"detail": "Post not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        like, created = Like.objects.get_or_create(
            user=request.user,
            post=post,
        )
        if not created:
            like.delete()
            return Response(
                {"detail": "Post unliked.", "liked": False},
                status=status.HTTP_200_OK,
            )
        return Response(
            {"detail": "Post liked.", "liked": True},
            status=status.HTTP_201_CREATED,
        )


class PostLikesView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, post_id):
        likes = Like.objects.filter(post_id=post_id).select_related('user')
        serializer = LikeSerializer(likes, many=True)
        return Response(serializer.data)
