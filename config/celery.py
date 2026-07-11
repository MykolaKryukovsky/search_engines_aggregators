import os
from celery import Celery
from celery.schedules import crontab


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()

app.conf.beat_schedule = {
    'scrape-news-every-10-minutes': {
        'task': 'news.tasks.scrape_external_news',
        'schedule': crontab(minute='*/10'),
    },
    'scrape-jobs-every-10-minutes': {
        'task': 'jobs.tasks.scrape_external_jobs',
        'schedule': crontab(minute='*/10'),
    },
}
