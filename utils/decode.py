from fastapi import HTTPException
import gzip
import io

def compress_image_data(file_content: bytes) -> bytes:
        try:
            with io.BytesIO() as compressed_stream:
                with gzip.GzipFile(fileobj=compressed_stream, mode='wb', compresslevel=9) as gz_file:
                    gz_file.write(file_content)
                return compressed_stream.getvalue()
        except Exception as e:
            raise HTTPException(status_code=500)