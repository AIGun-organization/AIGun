from starlette.responses import Response
import settings
from types import SimpleNamespace
from fastapi import Query, FastAPI
import redis.asyncio as redis
from fastapi_limiter import FastAPILimiter
from middleware.lifespan import on_startup
from middleware.limiter import RateLimiter
from middleware.request import Request



def request_init(*, verify: bool = True, limiter: bool = True):
    async def wrapper(request: Request, response: Response):
        request = Request.from_request(request)

        if verify:
            auth_verify(request)
            if not request.user.get("sub"):
                raise Exception()

            await check_account_valid(request)

        if limiter:
            await RateLimiter(
                times=settings.LIMITER_CONFIG["GLOBAL_THROTTLE_RATES"]["limit_times"],
                seconds=settings.LIMITER_CONFIG["GLOBAL_THROTTLE_RATES"]["limit_seconds"],
                identifier=get_id_or_ip
            )(request, response)
        return request

    return wrapper

def auth_verify(request: Request):

    request = Request.from_request(request)
    request.authorize()

    if not request.verified:
        verify_response = request.response_for_verify()
        raise AuthException(
            code=verify_response.get("code"),
            msg=verify_response.get("message"),
            status_code=verify_response.get("status"),
            request=request
        )

    return request


@on_startup
async def limiter_init(app: FastAPI):
    redis_client = await redis.Redis.from_url(settings.CACHE_URL, decode_responses=True)
    await FastAPILimiter.init(redis_client, prefix="aigun")


async def get_id_or_ip(request):
    auth_data = request.scope.get("auth_data")
    if auth_data and auth_data.data:
        return auth_data.data.get("id")

    ip = str(
            request.headers.get('CF-Connecting-IP') or \
            request.headers.get("X-Forwarded-For") or \
            request.headers.get("X-Real-IP") or \
            (request.client or SimpleNamespace(host='127.0.0.1')).host
        )
    return ip


async def get_id_or_ip_add_path(request):
    auth_data = request.scope.get("auth_data")
    if auth_data and auth_data.data:
        return auth_data.data.get("id") + ":" + request.scope["path"]

    ip = str(
        request.headers.get('CF-Connecting-IP') or \
        request.headers.get("X-Forwarded-For") or \
        request.headers.get("X-Real-IP") or \
        (request.client or SimpleNamespace(host='127.0.0.1')).host
    )

    return ip + ":" + request.scope["path"]


async def check_account_valid(request: Request):
    from apps.user import exceptions as user_exceptions
    slave_redis = request.context.slavecache.backend

    is_obsolete = await slave_redis.hget(f"dogex:user:info:{request.user_id}", "is_obsolete")

    if is_obsolete is None:
        return

    is_obsolete: int = int(is_obsolete.decode("utf-8"))

    if is_obsolete == 1:
        raise exceptions.UserObsoletedException(request=request)








class PaginationQueryParams:
    def __init__(self,
                 page: int = Query(default=settings.PAGE, ge=1),
                 page_size: int = Query(default=settings.PAGE_SIZE,
                                        ge=settings.MIN_PAGE_SIZE,
                                        le=settings.MAX_PAGE_SIZE,
                                        alias="size")) -> None:
        self.page = page
        self.page_size = page_size

