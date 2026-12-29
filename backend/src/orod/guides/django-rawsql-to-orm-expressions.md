+++
id = "django-rawsql-to-orm-expressions"
title = "Replace Django RawSQL with ORM expressions"
cwe_ids = ["CWE-89"]
rule_ids = ["B611"]
libraries = ["django"]
sources = ["https://docs.djangoproject.com/en/stable/ref/models/expressions/#raw-sql-expressions"]
version = "Django 3.2+"
+++
When: Code uses django.db.models.expressions.RawSQL() with variables placed in the SQL text.
Fix: Express the calculation with ORM objects such as F(), Value(), Case/When, Func, or Subquery with OuterRef inside annotate() or filter(). They bind every value and check field names against the model. Set output_field when the operands have different types.
Avoid: Keeping RawSQL() and only moving some values into params; the scanner reports every RawSQL() call, and any fragment still formatted into the text stays injectable.
```python
from django.db.models import Case, IntegerField, QuerySet, Value, When

def tag_first(qs: QuerySet, tag: str) -> QuerySet:
    return qs.annotate(
        tag_rank=Case(
            When(tag=tag, then=Value(0)),
            default=Value(1),
            output_field=IntegerField(),
        )
    ).order_by("tag_rank")
```
