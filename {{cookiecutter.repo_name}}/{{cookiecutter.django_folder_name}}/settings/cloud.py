# - {%- if cookiecutter.frontend_style == SPA or cookiecutter.frontend_style == SPA_NEXT %}
from corsheaders.defaults import default_headers

# - {% endif %}
from settings.base import *


DEBUG = False

if not IS_DOCKER_BUILD:
    # Static site url, used when we need absolute url but lack request object, e.g. in email sending.
    # - {%- if cookiecutter.frontend_style in [WEBAPP, WEBAPP_VITE] %}
    SITE_URL = env.str("DJANGO_SITE_URL")
    # - {%- elif cookiecutter.frontend_style == SPA %}
    SITE_URL = env.str("APP_SITE_URL")
    # - {%- elif cookiecutter.frontend_style == SPA_NEXT %}
    SITE_URL = env.str("APP_PUBLIC_SITE_URL")
    DJANGO_SITE_URL = env.str("APP_BACKEND_SITE_URL")
    CSRF_COOKIE_DOMAIN = env.str("DJANGO_CSRF_COOKIE_DOMAIN")

SESSION_COOKIE_SECURE = env.bool("DJANGO_SESSION_COOKIE_SECURE", default=True)

CSRF_TRUSTED_ORIGINS = [
    f"https://{host}"
    for host in env.list("DJANGO_CSRF_TRUSTED_ORIGINS", default=ALLOWED_HOSTS)
]

# CORS overrides
CORS_ORIGIN_ALLOW_ALL = False
CORS_EXPOSE_HEADERS = default_headers
CORS_ORIGIN_WHITELIST = [
    f"https://{host}"
    for host in env.list("DJANGO_CORS_ORIGIN_WHITELIST", default=ALLOWED_HOSTS)
]
# - {% endif %}

EMAIL_HOST = env.str("DJANGO_EMAIL_HOST", default="smtp.sparkpostmail.com")
EMAIL_PORT = env.int("DJANGO_EMAIL_PORT", default=587)
EMAIL_HOST_USER = env.str("DJANGO_EMAIL_HOST_USER", default="SMTP_Injection")
EMAIL_HOST_PASSWORD = env.str("DJANGO_EMAIL_HOST_PASSWORD", default="TODO (api key)")

STATIC_URL = env.str("DJANGO_STATIC_URL", default="/assets/")

# WhiteNoise serves the collected static files (Django admin, DRF browsable
# API, and - in WEBAPP mode - the prebuilt frontend) directly from gunicorn.
# Required here: the pod runs gunicorn with no nginx sidecar, and with
# DEBUG=False django.contrib.staticfiles does not serve static at runtime, so
# without WhiteNoise every STATIC_URL request 404s. Env-gated so a deployment
# that fronts static with its own webserver/CDN can disable it.
USE_WHITENOISE = env.bool("DJANGO_USE_WHITENOISE", default=True)

if USE_WHITENOISE:
    # This stack has no SecurityMiddleware (security headers are applied at the
    # ingress), so insert at the front - WhiteNoise should be as early as
    # possible so STATIC_URL requests short-circuit before session/auth.
    MIDDLEWARE.insert(0, "whitenoise.middleware.WhiteNoiseMiddleware")

    STORAGES["staticfiles"]["BACKEND"] = env.str(
        "DJANGO_WHITENOISE_BACKEND",
        default="whitenoise.storage.CompressedStaticFilesStorage",
    )

# Production logging - all INFO and higher messages go to info.log file.
# ERROR and higher messages additionally go to error.log file
LOGGING["loggers"][""] = {
    "handlers": ["console"],
    "level": "INFO",
    "filters": ["require_debug_false"],
}

if env.str("DJANGO_DISABLE_FILE_LOGGING", default="n") != "y":
    # Add file handlers
    LOGGING["handlers"].update(
        {
            "info_log": {
                "level": "INFO",
                "class": "logging.handlers.WatchedFileHandler",
                "filename": f"/var/log/{PROJECT_NAME}/info.log",
                "formatter": "default",
            },
            "error_log": {
                "level": "ERROR",
                "class": "logging.handlers.WatchedFileHandler",
                "filename": f"/var/log/{PROJECT_NAME}/error.log",
                "formatter": "default",
            },
        }
    )
    LOGGING["loggers"][""]["handlers"] = ["info_log", "error_log"]

else:
    LOGGING["handlers"].update(
        {"console": {"class": "logging.StreamHandler", "formatter": "default"}}
    )

# Enable {{ cookiecutter.django_media_engine }} storage
DEFAULT_FILE_STORAGE = f"{PROJECT_NAME}.storages.MediaStorage"
MEDIA_ROOT = env.str("DJANGO_MEDIA_ROOT", default="")
# - {% if cookiecutter.django_media_engine == S3 %}
AWS_STORAGE_BUCKET_NAME = env.str(
    "DJANGO_AWS_STORAGE_BUCKET_NAME", default=f"{PROJECT_NAME}-TODO"
)
AWS_ACCESS_KEY_ID = env.str("DJANGO_AWS_ACCESS_KEY_ID", default="***UNSET***")
AWS_SECRET_ACCESS_KEY = env.str("DJANGO_AWS_SECRET_ACCESS_KEY", default="***UNSET***")
# - {% elif cookiecutter.django_media_engine == GCS %}
GS_BUCKET_NAME = env.str("DJANGO_GS_BUCKET_NAME", default=f"{PROJECT_NAME}-TODO")
GS_PROJECT_ID = env.str("DJANGO_GS_PROJECT_ID", default="***UNSET***")

from google.oauth2 import service_account  # NOQA

GS_CREDENTIALS = service_account.Credentials.from_service_account_info(
    json.load(env.str("DJANGO_GS_CREDENTIALS", default="{}")),
)
# - {% endif %}


# In staging/prod we use {{ cookiecutter.django_media_engine }} for file storage engine when configured
# - {% if cookiecutter.django_media_engine == S3 %}
if _aws_bucket := env.str("DJANGO_AWS_STORAGE_BUCKET_NAME", default=""):
    STORAGES = {
        **STORAGES,
        "default": {
            "BACKEND": f"{DEFAULT_DJANGO_APP}.storages.MediaStorage",
        },
    }
    MEDIA_ROOT = env.str("DJANGO_MEDIA_ROOT", default="")
    AWS_STORAGE_BUCKET_NAME = _aws_bucket
    AWS_ACCESS_KEY_ID = env.str("DJANGO_AWS_ACCESS_KEY_ID", default="***UNSET***")
    AWS_SECRET_ACCESS_KEY = env.str("DJANGO_AWS_SECRET_ACCESS_KEY", default="***UNSET***")
    AWS_DEFAULT_ACL = "public-read"
    AWS_IS_GZIPPED = True
    AWS_S3_FILE_OVERWRITE = False
    AWS_S3_REGION_NAME = env.str("DJANGO_AWS_REGION", default="eu-north-1")
    AWS_S3_SIGNATURE_VERSION = "s3v4"
    # Should be True unless using s3 provider that doesn't support it (like DO)
    AWS_S3_ENCRYPTION = env.bool("DJANGO_AWS_S3_ENCRYPTION", default=True)

    # This helps get around a bug in boto3 (https://github.com/boto/boto3/issues/1644)
    # Details in https://github.com/jschneier/django-storages/issues/649
    AWS_S3_ADDRESSING_STYLE = "path"

    AWS_S3_OBJECT_PARAMETERS = {
        "CacheControl": "max-age=1209600",  # 2 weeks in seconds
    }

    # Only set DJANGO_AWS_S3_ENDPOINT_URL if it's defined in environment, fallback to default value in other cases
    # Useful for s3 provided by other parties than AWS, like DO.
    if _s3_endpoint_url := env.str("DJANGO_AWS_S3_ENDPOINT_URL", default=""):
        AWS_S3_ENDPOINT_URL = _s3_endpoint_url
        del _s3_endpoint_url

    del _aws_bucket
# - {% elif cookiecutter.django_media_engine == GCS %}
if _gs_bucket := env.str("DJANGO_GS_BUCKET_NAME", default=""):
    STORAGES = {
        **STORAGES,
        "default": {
            "BACKEND": f"{DEFAULT_DJANGO_APP}.storages.MediaStorage",
        },
    }

    GS_BUCKET_NAME = _gs_bucket
    GS_PROJECT_ID = env.str("DJANGO_GS_PROJECT_ID", default="***UNSET***")

    # pylint: disable-next=import-outside-toplevel
    import json  # noqa: PLC0415

    # pylint: disable-next=import-outside-toplevel
    from google.oauth2 import service_account  # noqa: PLC0415

    GS_CREDENTIALS = service_account.Credentials.from_service_account_info(
        json.load(env.str("DJANGO_GS_CREDENTIALS", default="{}")),
    )
    GS_DEFAULT_ACL = "publicRead"
    GS_FILE_OVERWRITE = False
    GS_CACHE_CONTROL = "max-age=1209600"  # 2 weeks in seconds

    del _gs_bucket
# - {%- endif %}
