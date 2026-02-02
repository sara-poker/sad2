from django.db import models
from django.db.models import Avg

from django.contrib.auth.models import AbstractUser
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin, BaseUserManager

from apps.setup.models import *

from config import settings


class Isp(models.Model):
    class Meta:
        verbose_name = 'ارائه دهنده خدمات'
        verbose_name_plural = 'ارائه دهندگان خدمات'

    CLOUD_CHOICE = (
        (1, 'True'),
        (0, 'False')
    )

    name = models.CharField(verbose_name='اسم', unique=True, db_index=True, max_length=80)
    url = models.CharField(max_length=30, verbose_name='آدرس', blank=True, null=True)
    country = models.ForeignKey(Country, verbose_name='کشور', related_name='isp_country', on_delete=models.PROTECT,
                                db_index=True)
    cloud = models.PositiveSmallIntegerField(verbose_name='وضعیت', choices=CLOUD_CHOICE, blank=True, null=True)

    def __str__(self):
        return self.name


class Vpn(models.Model):
    class Meta:
        verbose_name = 'فیلتر شکن'
        verbose_name_plural = 'فیلتر شکن ها'
        indexes = [
            models.Index(fields=["vpn_country", "name"]),
        ]

    PLATFORM_CHOICE = (
        (0, 'Android'),
        (1, 'Telegram'),
        (2, 'Windows'),
        (3, 'Chrome'),
        (4, 'Ios')
    )

    CHOICE = (
        (0, 'Free'),
        (1, 'Limited Free'),
        (2, 'Non-free')
    )

    name = models.CharField(verbose_name='اسم', max_length=100, unique=True, db_index=True)
    platform = models.PositiveSmallIntegerField(verbose_name='پلتفرم', choices=PLATFORM_CHOICE)
    vpn_maker = models.CharField(max_length=100, verbose_name='نام سازنده', blank=True, null=True)
    vpn_country = models.ForeignKey(Country, verbose_name='کشور سازنده', related_name='vpn_country',
                                    on_delete=models.PROTECT, blank=True, null=True, db_index=True)
    vpn_normal_user_fee = models.PositiveSmallIntegerField(verbose_name='وضعیت رایگان بودن', choices=CHOICE,
                                                           db_index=True)

    def __str__(self):
        return self.name


class Test(models.Model):
    class Meta:
        verbose_name = 'نتیجه تست'
        verbose_name_plural = 'نتایج تست ها'


        indexes = [
            models.Index(fields=["date_only", "city"]),
            models.Index(fields=["date_only", "operator"]),
            models.Index(fields=["date_only", "vpn"]),
            models.Index(fields=["date_only", "server_country"]),
            models.Index(fields=["date_only", "server_isp"]),

            models.Index(fields=["date_only", "city", "operator", "vpn"]),
        ]

    STATUS_CHOICE = (
        (0, 'Filter'),
        (1, 'Without Filter')
    )

    FILTER_CHOICE = (
        (0, 'Drop After Connect'),
        (1, 'Drop Pack Filter'),
        (2, 'Fast And Stable'),
        (3, 'Full Filter'),
        (4, 'Low Speed Or UnStable')
    )


    date = models.DateTimeField()
    date_only = models.DateField(db_index=True)

    city = models.CharField(verbose_name='شهر', max_length=100, db_index=True)
    vpn = models.ForeignKey(Vpn, related_name='vpns', on_delete=models.PROTECT)
    operator = models.ForeignKey(Operator, verbose_name='اپراتور', on_delete=models.PROTECT)

    status = models.PositiveSmallIntegerField(verbose_name='وضعیت', choices=STATUS_CHOICE, db_index=True)
    filter = models.PositiveSmallIntegerField(verbose_name='فیلترینگ', choices=FILTER_CHOICE, db_index=True)

    server_ip = models.GenericIPAddressField(verbose_name='آیپی سرور', blank=True, null=True)
    server_host = models.CharField(verbose_name='هاست سرور', blank=True, null=True, max_length=200)
    server_isp = models.ForeignKey(Isp, on_delete=models.PROTECT, verbose_name='ارائه دهنده سرور')
    server_country = models.ForeignKey(
        Country,
        verbose_name='کشور سرور',
        on_delete=models.PROTECT,
        related_name='server_country',
        blank=True,
        null=True
    )
    server_region = models.CharField(verbose_name='منطقه سرور', blank=True, null=True, max_length=150)
    server_city = models.CharField(verbose_name='شهر سرور', blank=True, null=True, max_length=80)

    server_latitude = models.DecimalField(verbose_name='عرض جغرافیایی سرور', max_digits=10, decimal_places=7,
                                          blank=True, null=True)
    server_longitude = models.DecimalField(verbose_name='طول جغرافیایی سرور', max_digits=10,
                                           decimal_places=7, blank=True, null=True)

    ping_speed = models.SmallIntegerField(verbose_name='سرعت پینگ', blank=True, null=True)
    ttl = models.SmallIntegerField(verbose_name='حجم بسته', blank=True, null=True)

    proxy_port = models.PositiveIntegerField(verbose_name='پورت پروکسی', blank=True, null=True)
    proxy_secret = models.CharField(verbose_name='رمز پروکسی', blank=True, null=True, max_length=200)

    def save(self, *args, **kwargs):
        if self.date and not self.date_only:
            self.date_only = self.date.date()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.vpn.name} | {self.city} | {self.date_only}"
