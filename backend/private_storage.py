"""Private PDF storage. S3-compatible Neon bucket in hosted mode; local filesystem only in explicit dev/test."""
import os, hashlib, io
from pathlib import Path

def enabled():
    return os.getenv('LKL_PDF_STORAGE_PROVIDER','local').lower() == 's3'

def client():
    import boto3
    return boto3.client('s3', region_name=os.environ['AWS_REGION'], endpoint_url=os.environ['AWS_ENDPOINT_URL_S3'], aws_access_key_id=os.environ['AWS_ACCESS_KEY_ID'], aws_secret_access_key=os.environ['AWS_SECRET_ACCESS_KEY'])

def put_pdf(local_path, report_id):
    p=Path(local_path);data=p.read_bytes();digest=hashlib.sha256(data).hexdigest();key=f'reports/{report_id}/{digest}.pdf'
    if enabled():
        bucket=os.environ['LKL_PDF_BUCKET'];client().put_object(Bucket=bucket,Key=key,Body=data,ContentType='application/pdf',ServerSideEncryption='AES256',Metadata={'sha256':digest,'report-id':report_id})
        return f's3://{bucket}/{key}',key,digest,len(data)
    if os.getenv('LKL_PDF_STORAGE_PROVIDER','local').lower() == 'volume':
        root=Path(os.getenv('LKL_DATA_DIR','/data')).resolve(); dest=root/'reports'/f'{report_id}-{digest}.pdf'; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_bytes(data); return str(dest),None,digest,len(data)
    return str(p.resolve()),None,digest,len(data)

def read_pdf(stored_path):
    if str(stored_path).startswith('s3://'):
        bucket,key=str(stored_path)[5:].split('/',1);return io.BytesIO(client().get_object(Bucket=bucket,Key=key)['Body'].read())
    p=Path(stored_path).resolve()
    return p if p.is_file() else None

def delete_pdf(stored_path):
    if str(stored_path).startswith('s3://'):
        bucket,key=str(stored_path)[5:].split('/',1);client().delete_object(Bucket=bucket,Key=key);return True
    p=Path(stored_path).resolve()
    if p.is_file():p.unlink();return True
    return False
