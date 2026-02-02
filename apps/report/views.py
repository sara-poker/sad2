from django.http import Http404
from django.views.generic import (TemplateView)
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Exists, OuterRef, Avg, Count, Q
from django.shortcuts import redirect, get_object_or_404
from django.utils import timezone
from django.core.cache import cache

from persiantools.jdatetime import JalaliDate

from web_project import TemplateLayout

from apps.test.models import Test, Isp, Vpn
from apps.report.serializers import *
from apps.report.utils import *

from rest_framework.views import APIView
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.response import Response
from rest_framework import status as drf_status


class HasValidSecretKey(BasePermission):
    message = "Invalid or missing secret key."

    def has_permission(self, request, view):
        secret = request.headers.get("X-SECRET-KEY")

        if not secret:
            return False

        return secret == 'IZIQ3PI5M3M7QoLT7nQEoz5-aEGj_fDxJpdriSeWx1XsWgXiPPaqCGLIHdQKm6WODcS2qVSkUtj8SIZlQjOfmCJ2itcT'


def convert_date(date):
    date = date.replace(" ", "")
    year = date[:4]
    month = date[5:7]
    day = date[8:10]
    return year + month + day


def convert_date2(date):
    date = str(date)
    year = date[:4]
    month = date[4:6]
    day = date[6:8]
    return year + "/" + month + "/" + day


def filter_date(date, queryset):
    selected_date_str = date.split("تا")
    if len(selected_date_str) == 2:
        start_date = convert_date(selected_date_str[0])
        end_date = convert_date(selected_date_str[1])
    else:
        start_date = convert_date(selected_date_str[0])
        end_date = start_date

    return queryset.filter(date__range=(start_date, end_date)).order_by('date')


def filter_date_year(date, queryset):
    date = int(date)
    if date == 0:
        return queryset
    start_date = date
    end_date = start_date + 10000

    return queryset.filter(date__gte=start_date, date__lte=end_date).order_by('date')


def filter_vpn(vpn, queryset):
    if vpn == "0":
        return queryset
    return queryset.filter(vpn_id=vpn)


def filter_country_server(country_server, queryset):
    if country_server == "0":
        return queryset
    return queryset.filter(server_country=country_server)


def filter_province(province, queryset):
    return queryset.filter(city=province)


def filter_country(country, queryset):
    if country == "0":
        return queryset
    return queryset.filter(vpn__vpn_country=country)


def filter_operator(oprator, queryset):
    return queryset.filter(oprator__in=oprator)


# Create your views here.
class ReportDashboardsView(TemplateView):
    template_name = "your_template.html"

    def get_context_data(self, **kwargs):
        context = TemplateLayout.init(self, super().get_context_data(**kwargs))

        # cached_data = cache.get("report:dashboard_data")
        #
        # if not cached_data:
        #     cached_data = calculate_report_dashboard_data()
        #     cache.set("report:dashboard_data", cached_data, timeout=86400)

        context.update({})

        return context



