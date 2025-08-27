from fastapi import FastAPI, Depends
from middleware.request import Request
from views.render import Text, Json, HTTPException


def on_init(app: FastAPI):

    @app.get('/', description="get_ip")
    async def _(request: Request):
        request = Request.from_request(request)
        return Text([request.now, request.ip])


    @app.get('/ping', description="health check")
    async def _():
        return Text('pong')

