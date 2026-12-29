+++
id = "django-extra-to-orm-expressions"
title = "Replace Django QuerySet.extra() with ORM expressions"
cwe_ids = ["CWE-89"]
rule_ids = ["B610"]
libraries = ["django"]
sources = ["https://docs.djangoproject.com/en/stable/ref/models/querysets/#extra", "https://docs.djangoproject.com/en/stable/ref/models/expressions/"]
version = "Django 3.2+"
+++
When: Code calls QuerySet.extra() with select, where, or tables arguments containing raw SQL fragments.
Fix: Rewrite the query using Django ORM expressions such as annotate(), filter(), F(), Case/When, Subquery(), or database functions. These APIs parameterize values automatically and validate field references against the model schema.
Avoid: Keeping QuerySet.extra(where=[...]) with formatted strings or moving raw interpolated SQL into another queryset method leaves SQL injection intact.
```python
from django.db.models import F, QuerySet

def active_discounted_items(qs: QuerySet) -> QuerySet:
    return qs.filter(is_active=True).annotate(
        final_price=F("price") - F("discount")
    )
```
