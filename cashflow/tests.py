import pytest
from django.test import TestCase
from .models import Status, Type, Categories, SubCategories, Transaction
from datetime import datetime, timezone
from django.db.utils import IntegrityError
from .forms import FormDate

def test_form_rejects_start_after_end():
    form = FormDate({'user_date_start': '2026-11-10', 'user_date_end': '2026-11-01'})
    assert not form.is_valid()


def test_form_accepts_correct_period():
    form = FormDate({'user_date_start': '2026-11-01', 'user_date_end': '2026-11-10'})
    assert form.is_valid()

def test_form_accepts_date():
    form = FormDate({'user_date_start': None, 'user_date_end': None})
    assert form.is_valid()
    assert form.cleaned_data['user_date_start'] is None

def test_form_accepts_date_empty():
    form = FormDate()
    assert form.is_bound is False

def test_form_accepts_date_eq():
    form = FormDate({'user_date_start': '2026-11-01', 'user_date_end': '2026-11-01'})
    assert form.is_valid()


@pytest.fixture
def refs(db):
    status = Status.objects.create(name_status='Бизнес')
    op_type = Type.objects.create(type_operation='Списание')
    category = Categories.objects.create(type=op_type,
                                         categories='Инфраструктура')
    subcategory = SubCategories.objects.create(subcategories='VPS',
                                               category=category)
    return status, op_type, category, subcategory

@pytest.fixture
def refs_t(db, refs):
    status, op_type, category, subcategory = refs
    transact = Transaction.objects.create(
        title='t1', status=status, operation_type=op_type,
        categories=category, subcategories=subcategory, amount=100,
        date=datetime(2026, 11, 10, 18, 0, tzinfo=timezone.utc),
    )
    return transact

def test_period_includes_last_day(refs_t):
    result = Transaction.objects.filter(date__lte='2026-11-10')
    assert result.count() == 1

def test_amount_zero(refs_t):
    transact = refs_t
    transact.amount = 0
    with pytest.raises(IntegrityError) as exc_info:
        transact.save()
    assert 'amount_gte_zero' in str(exc_info.value)
