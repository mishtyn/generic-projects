import os

from fastapi_storages import FileSystemStorage


storage = FileSystemStorage(
    path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp/")
)
