from .models import Widget

from celery import shared_task


@shared_task
def advanced_periodic_task(
    name="",
    **kwargs
):
    age = kwargs["age"]
    if age:
        return f"Hi {name}. You are {age} years old"
    else:
        return f"Hello {name}"


@shared_task
def add(x, y):
    return x + y


@shared_task
def periodic_task():
    return "This is periodic task"




@shared_task
def count_widgets():
    print(f"No of widgets: {Widget.objects.count()}")



@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_kwargs={"max_retries": 2, "countdown": 10 * 60},  # retry up to 2 times with 10 minutes between retries
)
def error_task(self):
    raise Exception("Test error")


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=5,  # Factor in seconds (first retry: 5s, second: 10s, third: 20s, etc.)
    retry_jitter=False,  # Set False to disable randomization (use exact values: 5s, 10s, 20s)
    retry_kwargs={"max_retries": 3},
)
def error_backoff_test(self):
    raise Exception("Test error")