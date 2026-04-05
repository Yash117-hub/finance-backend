from django.urls import path
from .views import (
    DashboardSummaryView,
    CategoryBreakdownView,
    MonthlyTrendView,
    WeeklyTrendView,
    RecentActivityView,
)

urlpatterns = [
    path("summary/",          DashboardSummaryView.as_view(),   name="dashboard-summary"),
    path("categories/",       CategoryBreakdownView.as_view(),  name="dashboard-categories"),
    path("trends/monthly/",   MonthlyTrendView.as_view(),       name="dashboard-trends-monthly"),
    path("trends/weekly/",    WeeklyTrendView.as_view(),        name="dashboard-trends-weekly"),
    path("recent/",           RecentActivityView.as_view(),     name="dashboard-recent"),
]
