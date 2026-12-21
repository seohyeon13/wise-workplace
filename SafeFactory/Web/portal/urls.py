from django.urls import path
from academy import views

urlpatterns=[
    path('',views.home),
    path('api/alive',views.alive),
    path('api/session',views.session),
    path('api/history',views.ledger),
    path('api/exam/<uuid:pk>',views.show),
    path('api/exam/<uuid:pk>/evidence',views.evidence),
    path('api/exam/<uuid:pk>/draft',views.draft),
    path('api/report/<uuid:pk>',views.review),
    path('api/report/<uuid:pk>/publish',views.publish),
    path('api/report/<uuid:pk>/edition/<int:version>',views.edition),
    path('api/native',views.native),
    path('api/auth/signup',views.signup),
    path('api/auth/login',views.signin),
    path('api/auth/logout',views.signout),
    path('api/company',views.company),
    path('api/company/types',views.company_types),
    path('api/company/trainees',views.company_trainees),
    path('api/course',views.course),
    path('api/course/start',views.course_start),
]
