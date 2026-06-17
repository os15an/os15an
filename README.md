# Instagram Clone API

A Django REST Framework-based Instagram clone with core social media features.

## Features

- **Users**: Registration, login/logout, profile management, search
- **Posts**: Create, view, delete posts with images
- **Comments**: Add and remove comments on posts
- **Likes**: Like/unlike posts (toggle)
- **Followers**: Follow/unfollow users, view followers/following lists
- **Feed**: Personalized feed of posts from followed users

## Setup

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/api/users/register/` | POST | Register a new user |
| `/api/users/login/` | POST | Login |
| `/api/users/logout/` | POST | Logout |
| `/api/users/me/` | GET | Current user profile |
| `/api/users/<username>/` | GET/PUT | View/edit user profile |
| `/api/users/search/?q=` | GET | Search users |
| `/api/posts/` | GET | List all posts |
| `/api/posts/create/` | POST | Create a post |
| `/api/posts/<id>/` | GET | Post detail |
| `/api/posts/<id>/delete/` | DELETE | Delete a post |
| `/api/posts/feed/` | GET | Personalized feed |
| `/api/comments/post/<id>/` | GET | List comments on a post |
| `/api/comments/post/<id>/create/` | POST | Add a comment |
| `/api/comments/<id>/delete/` | DELETE | Delete a comment |
| `/api/likes/toggle/<post_id>/` | POST | Like/unlike a post |
| `/api/likes/post/<post_id>/` | GET | List likes on a post |
| `/api/followers/toggle/<username>/` | POST | Follow/unfollow |
| `/api/followers/<username>/followers/` | GET | List followers |
| `/api/followers/<username>/following/` | GET | List following |

## Running Tests

```bash
python manage.py test
coverage run manage.py test && coverage report -m
```
