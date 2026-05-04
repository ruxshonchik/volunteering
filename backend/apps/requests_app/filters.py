import django_filters
from .models import Request


class RequestFilter(django_filters.FilterSet):
    turi = django_filters.CharFilter(field_name='turi', lookup_expr='exact')
    tuman = django_filters.CharFilter(field_name='tuman', lookup_expr='icontains')
    holati = django_filters.CharFilter(field_name='holati', lookup_expr='exact')
    dan = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='gte')
    gacha = django_filters.DateTimeFilter(field_name='created_at', lookup_expr='lte')

    class Meta:
        model = Request
        fields = ['turi', 'tuman', 'holati']
